import unittest

from pvharness.core import language
from pvharness.modules.electrical_design.earthing import checks


class Parameters:
    touch_voltage_v, rcd_ma = 50, 30
    earthing_system = "TT"

    def __init__(self, required):
        self.required_earth_ohm = required


class RequiredEarthTest(unittest.TestCase):
    def test_a_stricter_requirement_stays_open(self):
        with language.use("en"):
            self.assertEqual(len(checks.open_matters(Parameters(10))), 1)
            self.assertEqual(checks.open_matters(Parameters(None)), [])


if __name__ == "__main__":
    unittest.main()
