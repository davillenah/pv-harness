import json
import unittest
from pathlib import Path

from pvharness.core.errors import ParameterError, SelectionError
from pvharness.modules.electrical_design.inverter import domain, parameters
from pvharness.shared import hourly, strings
from tests.support import raw_inputs, raw_part

MONTH = {"delta": 0.0, "ws": 90.0, "H": 5.0, "Hd": 1.8, "days": 30, "ta": 18.0}
PLANE = hourly.Plane(-35.0, 10, 28, 0.2)
GENERATOR = domain.Generator(114, 580, -0.3, 43, 600)


class StringPlanTest(unittest.TestCase):
    def test_every_module_is_placed_and_paired_strings_are_equal(self):
        plan = strings.plan(114, strings.Inputs(2, 2, 2))
        self.assertEqual(plan, ((15, 15, 14, 14), (14, 14, 14, 14)))
        self.assertEqual(sum(map(sum, plan)), 114)

    def test_an_odd_count_cannot_make_identical_pairs(self):
        with self.assertRaises(SelectionError):
            strings.plan(113, strings.Inputs(2, 2, 2))


class HourlyTest(unittest.TestCase):
    def test_horizontal_plane_recovers_the_daily_irradiation(self):
        day = hourly.mean_day(MONTH, hourly.Plane(-35.0, 0, 0, 0.2))
        self.assertAlmostEqual(float(day.irradiance.sum() * day.step_h), MONTH["H"], delta=0.15)


class UnfeedableConfigurationTest(unittest.TestCase):
    """Runs on the invented inputs of an example, so that it needs no private project."""

    def raw(self, units):
        path = Path(__file__).resolve().parents[2] / "examples/ground-mounted/.pvharness/inputs/electrical-design.json"
        raw = json.loads(path.read_text(encoding="utf-8"))["inverter"]
        raw["configurations"] = [dict(raw["configurations"][0])] + [
            dict(id="too-many", inverter=raw["configurations"][0]["inverter"], units=units, removed_modules=0)]
        return raw

    def test_a_configuration_with_more_inputs_than_modules_is_left_out_not_fatal(self):
        study = domain.run(parameters.parse(self.raw(500)), PLANE, (MONTH,) * 12, GENERATOR)
        self.assertNotIn("too-many", study.evaluations)
        self.assertTrue(study.eligible)

    def test_when_no_configuration_can_be_arranged_the_reasons_are_given(self):
        raw = self.raw(500)
        raw["configurations"] = raw["configurations"][1:]
        with self.assertRaisesRegex(SelectionError, "too-many: .*too few"):
            domain.run(parameters.parse(raw), PLANE, (MONTH,) * 12, GENERATOR)


class StringWindowTest(unittest.TestCase):
    """A string of 13 to 21 modules fits a 200-850 V MPPT range with full power from 450 V (Voc cold 45.5 V)."""
    UNIT = {"vdc_max_v": 1000, "mppt_max_v": 850, "mppt_min_v": 200, "vfull_min_v": 450}
    GENERATOR = domain.Generator(204, 450, -0.3, 43, 500, 45.5, 37.9, 31.2)

    def evaluation(self):
        unit = type("Unit", (), {"value": lambda self, key: StringWindowTest.UNIT[key]})()
        return type("Evaluation", (), {"configuration": type("Configuration", (), {"inverter": unit})()})()

    def test_strings_inside_the_window_fit(self):
        self.assertTrue(domain.fits_window(self.evaluation(), ((17, 17),), self.GENERATOR))

    def test_strings_too_short_for_full_power_do_not_fit(self):
        self.assertFalse(domain.fits_window(self.evaluation(), ((12, 12),), self.GENERATOR))

    def test_strings_too_long_for_the_maximum_voltage_do_not_fit(self):
        self.assertFalse(domain.fits_window(self.evaluation(), ((22, 22),), self.GENERATOR))

    def test_without_module_voltages_the_window_is_not_checked(self):
        self.assertTrue(domain.fits_window(self.evaluation(), ((3, 3),), GENERATOR))


class InverterSelectionTest(unittest.TestCase):
    def setUp(self):
        self.p = parameters.parse(raw_part("inverter"))

    def study(self, generator=GENERATOR):
        return domain.run(self.p, PLANE, (MONTH,) * 12, generator)

    def test_adopted_configuration_meets_every_criterion(self):
        study = self.study()
        self.assertTrue(study.eligible)
        self.assertTrue(study.chosen.eligible(self.p.max_dc_ac))
        self.assertEqual(sum(map(sum, study.string_plan)), 114)

    def test_a_count_that_does_not_split_leaves_out_the_modules_that_keep_the_strings_identical(self):
        study = self.study(domain.Generator(115, 580, -0.3, 43, 600))
        pair = int(study.chosen.configuration.inverter.value("strings_per_mppt"))
        self.assertEqual(sum(map(sum, study.string_plan)) % pair, 0)
        self.assertEqual(study.chosen.removed, 115 - study.chosen.modules)
        self.assertGreaterEqual(study.chosen.removed, study.chosen.configuration.removed_modules)

    def test_clipping_is_never_negative_and_grows_with_irradiance(self):
        for e in self.study().evaluations.values():
            self.assertGreaterEqual(e.nominal.clipping_pct, 0)
            self.assertGreaterEqual(e.boosted.clipping_pct + 1e-9, e.nominal.clipping_pct)  # float noise around zero

    def test_oversized_generator_has_no_configuration(self):
        with self.assertRaises(SelectionError):
            self.study(domain.Generator(400, 580, -0.3, 43, 600))

    def test_unknown_inverter_is_rejected(self):
        raw = raw_part("inverter")
        raw["configurations"][0]["inverter"] = "missing"
        with self.assertRaises(ParameterError):
            parameters.parse(raw)


class ComparisonTest(unittest.TestCase):
    def setUp(self):
        self.raw = raw_part("inverter")

    def run_study(self, modules, **declared):
        p = parameters.parse(dict(self.raw, **declared))
        return p, domain.run(p, PLANE, (MONTH,) * 12, domain.Generator(modules, 580, -0.3, 43, 600))

    def test_a_configuration_that_removes_needless_modules_is_not_compared(self):
        _, small = self.run_study(84)
        self.assertEqual(small.superseded, ("B",))
        self.assertNotIn("B", small.evaluations)
        _, large = self.run_study(114)
        self.assertEqual(large.superseded, ())
        self.assertIn("B", large.evaluations)

    def test_a_minimum_ratio_rules_out_the_oversized_configuration(self):
        p, free = self.run_study(84)
        self.assertLess(free.chosen.ratio, 1)
        p, bounded = self.run_study(84, min_dc_ac=0.9)
        self.assertGreaterEqual(bounded.chosen.ratio, 0.9)
        self.assertEqual(bounded.adopted, "A")

    def test_the_minimum_ratio_cannot_exceed_the_maximum(self):
        with self.assertRaises(ParameterError):
            parameters.parse(dict(self.raw, min_dc_ac=1.9))


if __name__ == "__main__":
    unittest.main()
