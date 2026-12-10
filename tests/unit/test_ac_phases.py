import math
import unittest

from pvharness.modules.electrical_design.ac.domain import voltage_drop


class VoltageDropTest(unittest.TestCase):
    def test_single_phase_counts_both_conductors(self):
        self.assertAlmostEqual(voltage_drop(10, 100, 2.0, 1), 4.0)

    def test_three_phase_is_the_default(self):
        self.assertAlmostEqual(voltage_drop(10, 100, 2.0), math.sqrt(3) * 2.0)


if __name__ == "__main__":
    unittest.main()
