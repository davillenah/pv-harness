"""Cable losses weighted hour by hour (CHG-262): the loss falls with the square of the power."""
import copy
import unittest
from pathlib import Path
from types import SimpleNamespace

from pvharness.core.errors import ParameterError
from pvharness.core.storage import read_json
from pvharness.modules.energy_yield.production import domain, parameters

EXAMPLE = Path(__file__).resolve().parents[2] / "examples" / "ground-mounted" / ".pvharness" / "inputs" / "energy-yield.json"
MONTH = {"N": 12.0, "HT": 5.0, "days": 30}


class HourlyCableLossTest(unittest.TestCase):
    def test_a_flat_day_at_rated_power_keeps_the_rated_loss(self):
        self.assertAlmostEqual(domain.cable_load_factor([MONTH], [[1000.0] * 6], 100, 100), 1.0)

    def test_half_power_halves_the_loss(self):
        self.assertAlmostEqual(domain.cable_load_factor([MONTH], [[500.0] * 6], 100, 100), 0.5)

    def test_the_ac_side_is_clipped_at_the_inverter_rating(self):
        self.assertAlmostEqual(domain.cable_load_factor([MONTH], [[1200.0] * 6], 100, 80, 80), 1.0)

    def test_a_sinusoidal_day_is_below_the_rated_loss(self):
        factor = domain.cable_load_factor([MONTH], [None], 100, 100)
        peak = 3.141592653589793 * 5.0 / (2 * 12.0)  # peak irradiance in kW/m2 of the sinusoidal day
        self.assertAlmostEqual(factor, peak * 3.141592653589793 / 4, places=3)  # mean of sin² over mean of sin
        self.assertLess(factor, 1.0)

    def test_the_chain_uses_the_rated_loss_unless_asked(self):
        system = SimpleNamespace(months=(MONTH,), profiles=([500.0] * 6,), kwp=100, ac_kw=100)
        rated, hourly = SimpleNamespace(cable_losses="rated"), SimpleNamespace(cable_losses="hourly")
        self.assertEqual(domain._cable(rated, system, 1.0, "dc"), 1.0)
        self.assertAlmostEqual(domain._cable(hourly, system, 1.0, "dc"), 0.5)
        self.assertIsNone(domain._cable(hourly, system, None, "ac"))

    def test_an_unknown_model_is_refused(self):
        raw = copy.deepcopy(read_json(EXAMPLE)["production"])
        raw["cable_losses"] = "daily"
        with self.assertRaisesRegex(ParameterError, "cable_losses"):
            parameters.parse(raw)


if __name__ == "__main__":
    unittest.main()
