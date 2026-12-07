import unittest

from pvharness.core import language
from pvharness.modules.ac_design import checks


class Protection:
    short_circuit_ka, touch_voltage_v, rcd_ma = 6.0, 50, 30


class Parameters:
    protection = Protection()
    supply_transformers = ()
    nominal_voltage_v = 400
    earthing_system = "TT"

    def __init__(self, required):
        self.required_earth_ohm = required


class Context:
    source, load = None, {}
    connection, grid = "zero-export", {}


class RequiredEarthTest(unittest.TestCase):
    def test_a_stricter_requirement_stays_open(self):
        with language.use("en"):
            self.assertEqual(len(checks.open_matters(Parameters(10), Context())), 1)
            self.assertEqual(checks.open_matters(Parameters(None), Context()), [])


if __name__ == "__main__":
    unittest.main()
