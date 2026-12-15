"""FND-030: the grouping factor follows how the feeders are laid, column by column of IEC 60364-5-52 Table B.52.17."""
import unittest

from pvharness.core.errors import ParameterError
from pvharness.knowledge import cable_tables
from pvharness.shared.cable_ampacity import ARRANGEMENTS, feeder_ampacity_parts


class GroupingArrangementTest(unittest.TestCase):
    def setUp(self):
        self.tables = cable_tables.load_feeder()

    def factor(self, circuits, arrangement):
        return feeder_ampacity_parts(self.tables, "XLPE", "E", 35, 30, circuits, arrangement)[2]

    def test_two_circuits_take_the_column_of_their_arrangement(self):
        self.assertEqual([self.factor(2, a) for a in ARRANGEMENTS], [0.8, 0.85, 0.88, 0.87])

    def test_bunched_stays_the_default(self):
        self.assertEqual(feeder_ampacity_parts(self.tables, "XLPE", "E", 35, 30, 2)[2], 0.8)

    def test_a_single_layer_keeps_its_last_factor_beyond_nine_circuits(self):
        self.assertEqual(self.factor(12, "ladder"), 0.78)

    def test_one_circuit_has_no_reduction(self):
        self.assertEqual(self.factor(1, "ladder"), 1.0)

    def test_an_unknown_arrangement_is_refused(self):
        with self.assertRaises(ParameterError):
            self.factor(2, "buried")


if __name__ == "__main__":
    unittest.main()
