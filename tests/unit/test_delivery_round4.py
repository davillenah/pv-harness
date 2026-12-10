"""Fourth round of the delivery audit: clipping claim, export-limit source, metering count, degradation year 1,
declared DC RCD type, units and sources."""
import unittest

from pvharness.core import language
from pvharness.core.errors import ParameterError
from pvharness.modules.design_basis import parameters as basis_parameters
from pvharness.modules.site_loads_foundations import parameters as site_parameters
from pvharness.shared import export_limit
from tests.unit.test_delivery_round2 import grid, reports
from tests.unit.test_delivery_round3 import outputs

FULL = {"export_limit_kw": 40, "export_response_s": 2, "export_limit_source": "utility letter"}


class ClippingClaimTest(unittest.TestCase):
    def test_the_negligible_clause_is_not_printed_when_the_peak_exceeds_the_ac_power(self):
        for code, negligible, honest in (("en", "so it is negligible", "not stated to be negligible"),
                                         ("es", "por lo que resulta despreciable", "no se afirma que sea despreciable")):
            published, texts, _ = outputs("ground-mounted", code)
            self.assertGreater(published["inverter.clipping"]["peak_condition_dc_kw"], published["inverter.ac_power"])
            self.assertNotIn(negligible, texts["electrical-design"])
            self.assertIn(honest, texts["electrical-design"])

    def test_the_negligible_clause_returns_when_the_peak_stays_below_the_ac_power(self):
        def smaller(data):
            data["conditions"]["peak_irradiance_w_m2"] = 500

        _, _, texts = reports("ground-mounted", "en", edit={"inputs/design-basis.json": smaller})
        self.assertIn("so it is negligible", texts["electrical-design"])


class ExportLimitSourceTest(unittest.TestCase):
    def test_the_statement_names_the_source_and_leaves_compliance_to_the_utility(self):
        self.enterContext(language.use("en"))
        text = export_limit.statement(FULL)
        self.assertIn("source of the limit: utility letter", text)
        self.assertIn("to be confirmed by the utility", text)
        self.assertNotIn("is confirmed", text)

    def test_without_a_source_the_report_says_so_and_the_matter_is_open(self):
        self.enterContext(language.use("en"))
        declared = {k: v for k, v in FULL.items() if k != "export_limit_source"}
        self.assertIn("the source of the limit is not declared", export_limit.statement(declared))
        self.assertIn("source of the limit is not declared", export_limit.open_matter("export", declared))
        self.assertIsNone(export_limit.open_matter("export", FULL))

    def test_the_controller_matter_belongs_to_exporting_projects_only(self):
        self.enterContext(language.use("en"))
        self.assertIn("fail-safe", export_limit.controller_open_matter("export"))
        self.assertIsNone(export_limit.controller_open_matter("zero-export"))

    def test_the_source_is_a_validated_text(self):
        raw = dict(requirement="r", short="s", specification="x", board="b", export_limit_source="letter")
        self.assertEqual(basis_parameters.grid_profile(_reader(raw))["export_limit_source"], "letter")
        for bad in ("", "@@X@@", "x" * 201, 5):
            with self.assertRaises(ParameterError):
                basis_parameters.grid_profile(_reader({**raw, "export_limit_source": bad}))

    def test_the_memos_print_the_source_and_the_ac_memo_lists_the_controller(self):
        for code, source, utility in (("en", "source of the limit: utility connection-conditions letter",
                                       "to be confirmed by the utility"),
                                      ("es", "fuente del límite: carta de condiciones de conexión",
                                       "debe ser confirmado por la distribuidora")):
            _, blockers, texts = reports("ground-mounted", code)
            for module in ("electrical-design",):
                self.assertIn(source, texts[module])
                self.assertIn(utility, texts[module])
            self.assertTrue(any("fail-safe" in b or "a prueba de fallas" in b for b in blockers["electrical-design"]))

    def test_an_undeclared_source_is_an_open_matter_of_the_inverter_memo(self):
        def drop(data):
            data["grid"].pop("export_limit_source")

        edit = {"inputs/design-basis.json": drop, "inputs/i18n/en/design-basis.json": drop}
        _, blockers, texts = reports("ground-mounted", "en", edit=edit)
        self.assertTrue(any("source of the limit is not declared" in b for b in blockers["electrical-design"]))
        self.assertIn("source of the limit is not declared", texts["electrical-design"])


def _reader(raw):
    from pvharness.core.parameters import ParameterReader
    return ParameterReader(raw, "design-basis.grid")


class MeteringCountTest(unittest.TestCase):
    def test_the_text_and_the_table_give_the_same_count_of_transformers(self):
        _, _, texts = reports("ground-mounted", "en")
        text = texts["electrical-design"]
        self.assertIn("3 CT of ratio 200/5 A", text)
        self.assertIn("| Metering | 3 CT 200/5 A", text)
        self.assertNotIn("one current transformer", text)

    def test_the_conclusion_is_to_be_verified_and_has_no_bad_article(self):
        _, _, texts = reports("ground-mounted", "en")
        self.assertNotIn("an TT", texts["electrical-design"])
        self.assertNotIn("comply with", texts["electrical-design"])
        self.assertIn("are to be verified against", texts["electrical-design"])


class DegradationYearOneTest(unittest.TestCase):
    def test_year_one_is_defined_once_in_every_memo(self):
        published, texts, _ = outputs("ground-mounted")
        energy = f"{published['production.annual']:,.0f}"
        year_one = f"{published['production.annual'] * (1 - published['production.degradation']['first_year_pct'] / 100):,.0f}"
        production = texts["energy-yield"]
        self.assertIn(f"P50 production of {energy} kWh, before degradation", production)
        self.assertIn(f"so year 1 is {year_one} kWh", production)
        self.assertIn(f"| 1 | {year_one} |", production)
        self.assertNotIn("(year 1)", production)
        self.assertIn(f"Production before degradation (P50) | {energy} kWh", texts["economic-evaluation"])
        self.assertNotIn("Year 1 production", texts["economic-evaluation"])

    def test_the_surplus_text_refers_to_the_limit_and_the_curtailed_share(self):
        _, _, texts = reports("ground-mounted", "en")
        self.assertIn("as surplus, up to the declared export limit of 40 kW (curtailed share:", texts["energy-yield"])

    def test_without_a_limit_the_surplus_text_is_unchanged(self):
        from tests.unit.test_delivery_round2 import undeclared
        _, _, texts = reports("ground-mounted", "en", edit={"inputs/design-basis.json": undeclared})
        self.assertIn("as surplus; its value", texts["energy-yield"])


class DeclaredRcdTypeTest(unittest.TestCase):
    def test_the_inverter_publishes_the_declared_type_and_each_language_reads_its_own_wording(self):
        for code, quoted in (("en", "type declared in the data sheet of the inverter: Type B (RCMU)"),
                             ("es", "tipo declarado en la hoja de datos del inversor: Tipo B (RCMU)")):
            published, texts, _ = outputs("ground-mounted", code)
            self.assertIn("dc_rcd_type", published["inverter.unit"])
            self.assertIn(quoted, texts["electrical-design"])
            self.assertNotIn("Type B" if code == "es" else "Tipo B", texts["electrical-design"])


    def test_without_a_declared_type_the_clause_names_none(self):
        from pvharness.modules.electrical_design.earthing import families
        text = families.markers("TT", dict(EARTHING="TT", RCD_MA="30", RCD_A="0.03", TOUCH_V="50", RA_MAX="1"))
        self.assertNotIn("declared in the data sheet", text["CLAUSE_EARTH_RCD"])
        self.assertNotIn("{", text["CLAUSE_EARTH_RCD"])


class UnitsAndSourcesTest(unittest.TestCase):
    def test_the_irradiance_symbol_is_in_watts_per_square_metre(self):
        for code in ("en", "es"):
            _, _, texts = reports("ground-mounted", code)
            self.assertNotIn("| kW/m² |", texts["electrical-design"].split("$G_T$", 1)[1].split("\n")[0])
            self.assertIn("W/m² |", texts["electrical-design"].split("$G_T$ |", 1)[1].split("\n")[0])

    def test_the_foundation_table_says_what_was_verified(self):
        _, _, texts = reports("ground-mounted", "en")
        self.assertIn("Tension value against demand", texts["site-loads-foundations"])
        self.assertNotIn("| Verified |", texts["site-loads-foundations"])

    def test_a_dynamic_response_value_needs_its_source(self):
        from pvharness.core.parameters import ParameterReader
        base = dict(lowest_frequency_hz=2, response_name="Gust", response_value=0.85)
        with self.assertRaises(ParameterError):
            site_parameters._dynamic(ParameterReader({"dynamic": base}, "site"))
        found = site_parameters._dynamic(ParameterReader({"dynamic": {**base, "response_source": "R-1"}}, "site"))
        self.assertEqual(found.response_source, "R-1")

    def test_the_printed_gust_factor_carries_its_source(self):
        _, _, texts = reports("ground-mounted", "en")
        self.assertIn("Gust effect factor: 0.85 (Fictitious value of the example project)", texts["site-loads-foundations"])


if __name__ == "__main__":
    unittest.main()
