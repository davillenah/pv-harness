import unittest

from pvharness.modules.energy_storage import domain, parameters
from pvharness.core.storage import read_json
from tests.support import ROOT

EXAMPLES = ROOT / "src" / "pvharness" / "modules" / "energy_storage"
MONTHS = [dict(HT=6.0, days=31), dict(HT=2.0, days=30)]


def raw(**changes):
    return dict(read_json(EXAMPLES / "example.es.json"), **changes)


class EnergyStorageTest(unittest.TestCase):
    def run_study(self, system, dc_kwp=1.0, **changes):
        return domain.run(parameters.parse(raw(**changes)), system, MONTHS, dc_kwp)

    def test_demand(self):
        need = self.run_study("off-grid").demand
        self.assertAlmostEqual(need.daily_kwh, 3.75)
        self.assertAlmostEqual(need.essential_daily_kwh, 2.25)
        self.assertAlmostEqual(need.continuous_kw, 1.05)
        self.assertAlmostEqual(need.surge_kw, 2.55)

    def test_off_grid_stores_days_and_hybrid_stores_hours_of_the_essential_loads(self):
        alone, hybrid = self.run_study("off-grid").bank, self.run_study("hybrid").bank
        self.assertAlmostEqual(alone.required_kwh, 3.75 * 2 / (0.8 * 0.95 * 0.93))
        self.assertAlmostEqual(hybrid.required_kwh, 0.3 * 4 / (0.8 * 0.95 * 0.93))
        self.assertEqual((alone.units, hybrid.units), (3, 1))

    def test_unmet_demand_needs_a_sufficient_generator_off_grid(self):
        self.assertFalse(self.run_study("off-grid").supplied)
        self.assertFalse(self.run_study("off-grid", generator_kw=0.5).supplied)
        backed = self.run_study("off-grid", generator_kw=3.0)
        self.assertTrue(backed.supplied)
        self.assertAlmostEqual(backed.generator_hours, backed.annual_deficit_kwh / 3.0)
        self.assertTrue(self.run_study("hybrid").supplied)

    def test_the_array_needed_for_the_worst_month_leaves_no_deficit(self):
        needed = self.run_study("off-grid").pv_required_kwp
        self.assertLess(self.run_study("off-grid", dc_kwp=needed).annual_deficit_kwh, 1e-6)

    def test_both_example_languages_differ_only_in_text(self):
        english = parameters.parse(read_json(EXAMPLES / "example.en.json"))
        spanish = parameters.parse(raw())
        self.assertEqual((english.battery, english.performance_ratio), (spanish.battery, spanish.performance_ratio))


if __name__ == "__main__":
    unittest.main()
