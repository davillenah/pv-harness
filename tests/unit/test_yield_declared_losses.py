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
OPTIONAL = ("lid_pct", "quality_pct", "unavailability_pct", "auxiliary_pct", "module_source", "operation_source")


def parsed(**losses):
    raw = copy.deepcopy(read_json(EXAMPLE)["production"])
    for key in OPTIONAL:
        raw["losses"].pop(key, None)
    raw["losses"].update(losses)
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
