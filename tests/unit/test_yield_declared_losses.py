import math
import copy
import unittest
from pathlib import Path
from types import SimpleNamespace

from pvharness.core.errors import ParameterError
from pvharness.core.storage import read_json
from pvharness.modules.energy_yield import presenter
from pvharness.modules.energy_yield.production import domain, parameters

EXAMPLE = Path(__file__).resolve().parents[2] / "examples" / "ground-mounted" / ".pvharness" / "inputs" / "energy-yield.json"
OPTIONAL = ("lid_pct", "quality_pct", "unavailability_pct", "auxiliary_pct", "module_source", "operation_source",
            "letid_pct", "snow_pct", "spectral_pct", "site_source")


def parsed(**losses):
    raw = copy.deepcopy(read_json(EXAMPLE)["production"])
    for key in OPTIONAL:
        raw["losses"].pop(key, None)
    raw["losses"].update(losses)
    raw.pop("inverter_curve", None)  # its own test below
    raw.pop("cable_losses", None)  # its own test: test_hourly_cable_losses
    return parameters.parse(raw)


def results(p):
    production = SimpleNamespace(parameters=p)
    return SimpleNamespace(of=lambda name: production)


SYSTEM = SimpleNamespace(rows_loss_pct=None, obstacle_loss_pct=None, incidence_loss_pct=1.0, dc_loss_pct=1.0,
                         inverter_efficiency=0.98, ac_loss_pct=0.5, months=({"N": 12.0, "HT": 5.0, "days": 30},))
MODULE = dict(lid_pct=1.5, quality_pct=0.5, module_source="datasheet")
OPERATION = dict(unavailability_pct=1.0, auxiliary_pct=0.2, operation_source="operator")


class DeclaredLossesTest(unittest.TestCase):
    def test_declared_losses_enter_the_chain(self):
        found = dict(domain.fixed_losses(parsed(**MODULE, **OPERATION), SYSTEM))
        self.assertEqual((found["lid"], found["quality"], found["unavailability"], found["auxiliary"]), (1.5, 0.5, 1.0, 0.2))

    def test_undeclared_losses_stay_out_and_open(self):
        p = parsed()
        self.assertFalse({"lid", "quality", "unavailability", "auxiliary"} & dict(domain.fixed_losses(p, SYSTEM)).keys())
        topics = presenter.open_topics(results(p))
        self.assertIn("lid_quality", topics)
        self.assertIn("availability", topics)

    def test_each_pair_closes_its_open_aspect(self):
        topics = presenter.open_topics(results(parsed(**MODULE)))
        self.assertNotIn("lid_quality", topics)
        self.assertIn("availability", topics)

    def test_a_pair_is_declared_whole_and_with_its_source(self):
        for bad in ({"lid_pct": 1.0}, {"lid_pct": 1.0, "quality_pct": 0.0}, {"unavailability_pct": 1.0, "auxiliary_pct": 0.1}):
            with self.subTest(bad=bad), self.assertRaises(ParameterError):
                parsed(**bad)

    def test_snow_spectral_and_letid_enter_the_dc_side_of_the_chain(self):
        p = parsed(**MODULE, letid_pct=0.5, snow_pct=2.0, spectral_pct=-0.5, site_source="snow study")
        found = dict(domain.fixed_losses(p, SYSTEM))
        self.assertEqual((found["letid"], found["snow"], found["spectral"]), (0.5, 2.0, -0.5))
        self.assertTrue({"letid", "snow", "spectral"} <= set(domain.DC_SIDE))
        said = presenter.read_json(Path(presenter.__file__).parent / "words.en.json")
        text = presenter._site_and_letid(said, p.losses)
        self.assertRegex(text, r"LeTID, 0[.,]50 %")
        self.assertRegex(text, r"snow loss of 2[.,]00 %")
        self.assertIn("snow study", text)

    def test_snow_spectral_and_letid_need_their_source(self):
        for bad in ({"letid_pct": 0.5}, {"snow_pct": 1.0}, {"spectral_pct": 0.5}):
            with self.subTest(bad=bad), self.assertRaisesRegex(ParameterError, "source"):
                parsed(**bad)

    def test_snow_and_letid_are_never_a_gain(self):
        for bad in ({"snow_pct": -1.0, "site_source": "x"}, {"letid_pct": -0.5, "module_source": "x"}):
            with self.subTest(bad=bad), self.assertRaises(ParameterError):
                parsed(**bad)

    def test_nothing_is_said_when_they_are_not_declared(self):
        self.assertEqual(presenter._site_and_letid({}, parsed().losses), "")


if __name__ == "__main__":
    unittest.main()


class DcEnergyTest(unittest.TestCase):
    def test_dc_energy_keeps_only_the_losses_before_the_inverter(self):
        months = ({"HT": 5.0, "days": 30}, {"HT": 4.0, "days": 31})
        system = SimpleNamespace(kwp=10.0, months=months)
        study = SimpleNamespace(thermal=(0.05, 0.02),
                                fixed_losses=(("soiling", 2.0), ("dc", 1.0), ("inverter", 3.0), ("ac", 0.5), ("other", 2.0)))
        found = domain.dc_energy(system, study)
        self.assertAlmostEqual(found[0], 10 * 5 * 30 * 0.95 * 0.98 * 0.99)
        self.assertAlmostEqual(found[1], 10 * 4 * 31 * 0.98 * 0.98 * 0.99)


class LowLightTest(unittest.TestCase):
    def test_one_point_fits_k1_through_the_declared_efficiency(self):
        from pvharness.modules.energy_yield.production.parameters import LowLight
        k1, k2 = domain.low_light_coefficients(((200, 96.5),))
        self.assertAlmostEqual(1 + k1 * math.log(0.2), 0.965)
        self.assertEqual(k2, 0.0)
        flat = domain.low_light_loss(LowLight(((200, 100.0),), "s"), ({"N": 12.0, "HT": 5.0, "days": 30},))
        self.assertAlmostEqual(flat, 0.0)
        loss = domain.low_light_loss(LowLight(((200, 96.5),), "s"), ({"N": 12.0, "HT": 5.0, "days": 30},))
        self.assertTrue(0 < loss < 3.5)

    def test_two_points_fit_both_coefficients_exactly(self):
        k1, k2 = domain.low_light_coefficients(((200, 96.0), (500, 99.0)))
        for g, eta in ((200, 0.96), (500, 0.99)):
            s = math.log(g / 1000)
            self.assertAlmostEqual(1 + k1 * s + k2 * s * s, eta)


class InverterCurveTest(unittest.TestCase):
    """CHG-150: the inverter loss from its part-load curve, weighted by the energy of every hour."""

    MONTHS = ({"N": 12.0, "HT": 5.0, "days": 30},)

    def curve(self, *points):
        return parameters.InverterCurve(points, "datasheet")

    def test_a_flat_curve_gives_its_constant_loss(self):
        loss = domain.inverter_curve_loss(self.curve((10, 97.0), (100, 97.0)), self.MONTHS, (None,), 100, 80, (0.9,))
        self.assertAlmostEqual(loss, 3.0)

    def test_a_poor_part_load_raises_the_loss_and_an_oversized_inverter_more(self):
        curve = self.curve((5, 90.0), (20, 97.0), (100, 98.0))
        matched = domain.inverter_curve_loss(curve, self.MONTHS, (None,), 100, 80, (0.9,))
        oversized = domain.inverter_curve_loss(curve, self.MONTHS, (None,), 100, 400, (0.9,))
        self.assertTrue(2.0 < matched < oversized)

    def test_the_curve_replaces_the_catalogue_value_in_the_chain(self):
        raw = copy.deepcopy(read_json(EXAMPLE)["production"])
        raw["inverter_curve"] = {"points": [[10, 97.0], [100, 97.0]], "source": "datasheet"}
        p = parameters.parse(raw)
        system = SimpleNamespace(**dict(vars(SYSTEM), kwp=100, ac_kw=80, nmot_c=45, g_pmax_pct=-0.35,
                                        months=({"N": 12.0, "HT": 5.0, "days": 30, "ta": 20.0},)))
        self.assertAlmostEqual(dict(domain.fixed_losses(p, system))["inverter"], 3.0)

    def test_points_must_rise_in_load_and_carry_a_source(self):
        raw = copy.deepcopy(read_json(EXAMPLE)["production"])
        for bad in ({"points": [[50, 98], [10, 96]], "source": "s"}, {"points": [[50, 98]], "source": "s"},
                    {"points": [[10, 96], [50, 98]], "source": ""}):
            raw["inverter_curve"] = bad
            with self.subTest(bad=bad), self.assertRaises(ParameterError):
                parameters.parse(raw)


class ModuleFacesTest(unittest.TestCase):
    def test_monofacial_closes_the_bifacial_gain_and_bifacial_keeps_it_open(self):
        mono = SimpleNamespace(emissions=None, losses=SimpleNamespace(module_declared=False, operation_declared=False),
                               low_light=None, module_faces="monofacial")
        results = SimpleNamespace(of=lambda name: SimpleNamespace(parameters=mono), available={})
        self.assertNotIn("bifacial", presenter.open_topics(results))
        results = SimpleNamespace(of=lambda name: SimpleNamespace(parameters=SimpleNamespace(**dict(vars(mono), module_faces="bifacial"))),
                                  available={})
        self.assertIn("bifacial", presenter.open_topics(results))

    def test_faces_need_a_known_value_and_a_source(self):
        raw = copy.deepcopy(read_json(EXAMPLE)["production"])
        for faces, source in (("trifacial", "datasheet"), ("monofacial", " ")):
            with self.assertRaises(ParameterError):
                parameters.parse(dict(raw, module_faces=faces, module_faces_source=source))


class CascadeTest(unittest.TestCase):
    def test_cascade_ends_at_the_delivered_energy_and_passes_through_e_dc(self):
        system = SimpleNamespace(kwp=10.0, months=({"HT": 5.0, "days": 30},), clipping_pct=1.0)
        study = SimpleNamespace(thermal_yearly_pct=4.0, fixed_losses=(("soiling", 2.0), ("dc", 1.0), ("inverter", 3.0)),
                                thermal=(0.04,))
        steps = domain.cascade(system, study)
        self.assertEqual([key for key, _, _ in steps], ["reference", "thermal", "soiling", "dc", "inverter", "clipping"])
        self.assertAlmostEqual(steps[0][2], 1500.0)
        self.assertAlmostEqual(steps[3][2], domain.dc_energy(system, study)[0])
        self.assertAlmostEqual(steps[-1][2], 1500 * 0.96 * 0.98 * 0.99 * 0.97 * 0.99)


class LoadBalanceTest(unittest.TestCase):
    def test_hourly_shares_cover_the_day_symmetrically(self):
        share = domain.hourly_share(11.0)
        self.assertAlmostEqual(sum(share), 1.0)
        self.assertEqual(share[0], 0.0)
        self.assertAlmostEqual(share[11], share[12])

    def test_self_consumption_and_surplus_add_up_to_the_production(self):
        system = SimpleNamespace(months=({"N": 12.0, "days": 30}, {"N": 10.0, "days": 31}))
        study = SimpleNamespace(energy_day=(200.0, 120.0))
        pv, used, surplus, grid = domain.load_balance(system, study, [10.0] * 24)
        self.assertAlmostEqual(used + surplus, 200 * 30 + 120 * 31)
        self.assertAlmostEqual(used + grid, 10 * 24 * 61)
        self.assertAlmostEqual(sum(pv), (200 * 30 + 120 * 31) / 365)

    def test_declared_curves_need_their_source(self):
        raw = copy.deepcopy(read_json(EXAMPLE)["production"])
        raw["use"]["demand_source"] = ""
        with self.assertRaises(ParameterError):
            parameters.parse(raw)
        raw["use"]["demand_source"] = "meter"
        raw["use"]["daily_profile_kw"] = [1.0] * 23
        with self.assertRaises(ParameterError):
            parameters.parse(raw)


class CurtailmentAfterLoadTest(unittest.TestCase):
    """Audit 2026-12-10: with a declared 24 h load the export limit acts on the export, not on the whole output."""

    def system(self):
        return SimpleNamespace(export_limit_kw=40.0, curtailed_pct=12.0, months=({"N": 12.0, "HT": 6.0, "days": 30},))

    def test_a_load_that_takes_the_peak_leaves_nothing_to_curtail(self):
        found = domain.curtailment(self.system(), 30000.0, (600.0,), (40.0,) * 24)  # peak 78.5 kW
        self.assertTrue(found.after_load)
        self.assertEqual(found.curtailed_kwh, 0.0)

    def test_without_load_the_export_is_the_surplus_above_the_limit(self):
        day = 600.0
        expected = 30 * sum(max(day * s - 40.0, 0.0) for s in domain.hourly_share(12.0))
        found = domain.curtailment(self.system(), 30000.0, (day,), (0.0,) * 24)
        self.assertAlmostEqual(found.curtailed_kwh, expected)
        self.assertGreater(expected, 0)

    def test_without_a_profile_the_inverter_share_is_kept(self):
        found = domain.curtailment(self.system(), 30000.0)
        self.assertFalse(found.after_load)
        self.assertAlmostEqual(found.curtailed_kwh, 3600.0)
