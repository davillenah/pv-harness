"""The cable tables as data: what the standards hold, read into the pure structure, and how a value is derived."""
import unittest

from pvharness.core.errors import ParameterError
from pvharness.knowledge import cable_tables
from pvharness.shared import cable_ampacity as ca

FLAT = ca.CableTables(60.0, {"free_air": {4: 55}}, ((60.0, 1.0), (70.0, 0.91), (80.0, 0.82)))


class TemperatureFactorTest(unittest.TestCase):
    def test_rows_are_exact_and_between_them_linear(self):
        self.assertEqual(ca.temperature_factor(FLAT, 70), 0.91)
        self.assertAlmostEqual(ca.temperature_factor(FLAT, 75), 0.865)

    def test_below_the_base_ambient_there_is_no_credit(self):
        self.assertEqual(ca.temperature_factor(FLAT, 20), 1.0)

    def test_above_the_table_is_an_error(self):
        with self.assertRaises(ParameterError):
            ca.temperature_factor(FLAT, 81)

    def test_a_missing_section_is_an_error_not_a_guess(self):
        with self.assertRaises(ParameterError):
            ca.base_ampacity(FLAT, "free_air", 6)


class StoredTablesTest(unittest.TestCase):
    def test_the_pv_cable_table_is_read_with_its_three_installations(self):
        tables = cable_tables.load()
        self.assertEqual(sorted(tables.base_a), sorted(ca.INSTALLATIONS))
        self.assertEqual(tables.base_a["free_air"][4], 55)

    def test_the_feeder_table_has_every_method_for_both_insulations(self):
        tables = cable_tables.load_feeder()
        self.assertEqual(sorted(tables.base_a), sorted((i, m) for i in ca.INSULATIONS for m in ca.FEEDER_METHODS))
        self.assertEqual(tables.base_a[("XLPE", "C")][25], 119)

    def test_a_single_core_in_free_air_has_no_value_below_25_mm2(self):
        self.assertNotIn(16, cable_tables.load_feeder().base_a[("XLPE", "F")])

    def test_pvc_has_no_factor_above_60_c(self):
        self.assertEqual(max(a for a, _ in cable_tables.load_feeder().factors["PVC"]), 60)


class GroupingTest(unittest.TestCase):
    def test_the_next_tabulated_group_size_is_used(self):
        tables = cable_tables.load_feeder()
        self.assertAlmostEqual(ca.feeder_ampacity(tables, "XLPE", "C", 25, 30, 10), 119 * 0.45)  # 12 circuits row

    def test_more_circuits_than_the_table_is_an_error(self):
        with self.assertRaises(ParameterError):
            ca.feeder_ampacity(cable_tables.load_feeder(), "XLPE", "C", 25, 30, 21)


if __name__ == "__main__":
    unittest.main()
