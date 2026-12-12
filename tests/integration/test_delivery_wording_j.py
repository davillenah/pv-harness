"""Wording of the delivered memos: bounds, caps, declared limits and rows that must not show a placeholder."""
import tempfile
import unittest

from pvharness.modules.energy_yield.production import domain
from tests.integration.test_examples import run


def reports(language, name="ground-mounted"):
    with tempfile.TemporaryDirectory() as temp:
        pipeline, results = run(name, language, temp)
        return {r.module_id: (pipeline.build / r.module_id / "report.md").read_text(encoding="utf-8")
                for r in results}


class ExportingExampleTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.en, cls.es = reports("en"), reports("es")

    def test_the_boosted_clipping_is_a_sensitivity_not_an_upper_bound(self):
        for text in (self.en["electrical-design"], self.es["electrical-design"]):
            self.assertNotIn("upper bound of clipping", text)
            self.assertNotIn("cota superior del recorte.", text)
        self.assertIn("is not an upper bound of the clipping at the peaks", self.en["electrical-design"])

    def test_the_caveat_follows_the_peak_condition(self):
        text = self.en["electrical-design"]
        row = next(line for line in text.splitlines() if line.startswith("| Annual energy clipping"))
        above = "above the" in text and "kW of AC power" in text and "not above" not in text
        self.assertEqual("not an assurance" in row, above)

    def test_an_inverter_without_a_battery_input_lists_no_battery_rows(self):
        self.assertNotIn("Battery inputs", self.en["electrical-design"])
        self.assertNotIn("Entradas de batería / rango", self.es["electrical-design"])
        self.assertNotIn("Charge / discharge current", self.en["electrical-design"])

    def test_the_export_sections_state_the_declared_limit(self):
        self.assertIn("The declared export limit is 40 kW", self.en["electrical-design"])
        self.assertIn("El límite de inyección declarado es de 40 kW", self.es["electrical-design"])
        self.assertIn("within the declared export limit", self.en["electrical-design"])

    def test_the_maximum_input_power_agrees_with_its_noun(self):
        self.assertIn("utilizada al", self.es["electrical-design"])
        self.assertNotIn("utilizado al", self.es["electrical-design"])

    def test_the_curtailment_is_an_estimate_not_an_upper_bound(self):
        text = self.en["energy-yield"]
        # with the declared 24 h load the limit acts on the export left after the load (audit 2026-12-10)
        self.assertIn("acts on the exported energy", text)
        self.assertNotIn("it is an upper bound", text)

    def test_the_economics_state_their_production_and_the_curtailed_energy(self):
        text = self.en["economic-evaluation"]
        self.assertIn("before degradation and without an export limit", text)
        self.assertIn("are curtailed", text)
        self.assertIn("se recortan", self.es["economic-evaluation"])

    def test_the_residual_current_row_is_not_garbled(self):
        self.assertNotIn("mA + residual", self.en["electrical-design"])
        self.assertNotIn("mA + diferencial", self.es["electrical-design"])
        self.assertIn("Residual current device, ", self.en["electrical-design"])

    def test_the_ac_scope_excludes_only_the_utility_equipment(self):
        self.assertNotIn("- the utility service entrance and metering;", self.en["electrical-design"])
        self.assertIn("metering equipment and service line of the utility", self.en["electrical-design"])

    def test_no_placeholder_voltage_limit_row(self):
        self.assertNotIn("| – V |", self.en["design-basis"])
        self.assertNotIn("| – V |", self.es["design-basis"])


class SelfUseTest(unittest.TestCase):
    MONTHS = [dict(N=12.0, days=30)] * 12

    def test_the_energy_used_never_exceeds_what_the_load_takes(self):
        energy = [10000.0] * 12
        for window in (2, 4, 8):
            share = domain.used_fraction(window, self.MONTHS, energy, load_kw=30)
            self.assertLessEqual(share * sum(energy), 30 * window * 360 + 1e-6)

    def test_without_a_load_power_the_production_inside_the_window_is_used(self):
        energy = [10000.0] * 12
        self.assertGreater(domain.used_fraction(4, self.MONTHS, energy), domain.used_fraction(4, self.MONTHS, energy, 30))

    def test_a_large_load_changes_nothing(self):
        energy = [10000.0] * 12
        self.assertAlmostEqual(domain.used_fraction(4, self.MONTHS, energy, 1e9), domain.used_fraction(4, self.MONTHS, energy))
