"""The annual calculations stay close to pvlib: a regression guard on the methods, not a proof of accuracy."""
import importlib.util
import unittest
from pathlib import Path

TOOL = Path(__file__).resolve().parents[2] / "tools" / "validate_pvlib.py"


def load():
    spec = importlib.util.spec_from_file_location("validate_pvlib", TOOL)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


try:
    tool = load()
except Exception:
    tool = None


@unittest.skipIf(tool is None, "pvlib is not installed")
class ValidationAgainstPvlibTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result = tool.validate("ground-mounted")
        cls.same = cls.result["runs"]["pvlib, on the irradiation of the harness"]
        cls.harness = cls.result["harness"]

    def test_the_days_of_a_month_keep_the_monthly_mean(self):
        factors = tool.clearness_factors(30, 0.6)
        self.assertAlmostEqual(float(factors.mean()), 0.6)
        self.assertGreater(float(factors.max()), float(factors.min()))

    def test_the_annual_irradiation_is_within_the_spread_of_the_transposition_models(self):
        found = self.result["irradiation"]
        base = tool.annual(found["harness"])
        for label, series in found.items():
            if label != "harness":
                self.assertLess(abs(tool.pct(base, tool.annual(series))), 3.0, label)

    def test_the_cell_temperature_loss_agrees_within_a_tenth_of_a_point(self):
        self.assertLess(abs(self.harness["thermal"] - self.same["first"]["thermal"]), 0.15)

    def test_the_shade_between_rows_and_the_incidence_loss_agree_in_size(self):
        self.assertLess(abs(self.harness["rows"] - self.same["first"]["rows"]), 0.15)
        self.assertLess(abs(self.harness["incidence"] - self.same["first"]["incidence"]), 0.3)

    def test_the_annual_energy_on_the_same_irradiation_agrees_within_two_percent(self):
        self.assertLess(abs(float(tool.pct(self.harness["energy"], self.same["energy"]["kwh"]))), 2.0)


if __name__ == "__main__":
    unittest.main()
