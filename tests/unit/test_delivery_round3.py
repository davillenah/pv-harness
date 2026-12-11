"""Third round of the delivery audit: peak condition, area table, optional wind wording, scope lead-ins."""
import re
import tempfile
import unittest
from pathlib import Path

from pvharness.core.simulation import UNMET_DEMAND, UNVERIFIED_DEMAND
from pvharness.core.storage import read_json
from tests.unit.test_delivery_round2 import reports, run_edited


def outputs(example, code="en", edit=None):
    """Published outputs of every module, by name, and the report texts of an example run."""
    with tempfile.TemporaryDirectory() as temp:
        pipeline, _ = run_edited(example, code, temp, edit)
        exchange = read_json(next(Path(temp).rglob("exchange.json")))
        texts = {p.parent.name: p.read_text(encoding="utf-8") for p in Path(temp).rglob("report.md")}
    published = {o["name"]: o["value"] for m in exchange["modules"] for o in m["outputs"]}
    return published, texts, exchange


def table_after(text, heading):
    """The lines of the table that follows a heading."""
    block = text.split(heading, 1)[1].split("\n\n")[1]
    return [line for line in block.splitlines() if line.startswith("|")]


class PeakConditionTest(unittest.TestCase):
    def test_the_effective_peak_is_computed_for_the_stated_condition_not_from_the_mean_day(self):
        published, texts, _ = outputs("ground-mounted")
        clipping = published["inverter.clipping"]
        electrical = published["pv_module.electrical"]
        expected = published["inverter.modules"] * electrical["p_pico_modulo"] / 1000
        self.assertAlmostEqual(clipping["peak_condition_dc_kw"], expected)
        self.assertGreater(clipping["peak_condition_dc_kw"], clipping["peak_dc_kw"])  # the mean-day peak hides it
        shown = re.search(r"delivers up to ([\d.,]+) kW", texts["energy-yield"])
        self.assertEqual(shown.group(1), f"{clipping['peak_condition_dc_kw']:.1f}")

    def test_the_inverter_memo_reports_the_peak_against_the_ac_power_and_the_dc_limit(self):
        for code, words in (("en", ("design peak condition", "underestimates the clipping")),
                            ("es", ("condición de pico de diseño", "subestima el recorte"))):
            published, texts, _ = outputs("ground-mounted", code)
            peak = f"{published['inverter.clipping']['peak_condition_dc_kw']:.1f}".replace(".", "," if code == "es" else ".")
            for word in words:
                self.assertIn(word, texts["electrical-design"])
            self.assertIn(peak, texts["electrical-design"])

    def test_the_open_matter_appears_exactly_when_the_peak_exceeds_the_ac_power(self):
        _, blockers, _ = reports("ground-mounted", "en")
        published, _, _ = outputs("ground-mounted")
        above = published["inverter.clipping"]["peak_condition_dc_kw"] > published["inverter.ac_power"]
        found = any("clipping at peaks is not quantified" in b for b in blockers["electrical-design"])
        self.assertTrue(above)
        self.assertEqual(found, above)

    def test_no_open_matter_when_the_peak_stays_below_the_ac_power(self):
        def smaller(data):
            data["conditions"]["peak_irradiance_w_m2"] = 500

        _, blockers, texts = reports("ground-mounted", "en", edit={"inputs/design-basis.json": smaller})
        self.assertFalse(any("not quantified" in b for b in blockers["electrical-design"]))
        self.assertIn("not above the", texts["electrical-design"])


class BoostCommentTest(unittest.TestCase):
    def test_the_production_memo_does_not_claim_no_clipping_when_the_peak_exceeds_the_ac_power(self):
        for code, claim, honest in (("en", "with no clipping in the inverter", "does not quantify it"),
                                    ("es", "sin recorte en el inversor", "no lo cuantifica")):
            _, texts, _ = outputs("ground-mounted", code)
            self.assertNotIn(claim, texts["energy-yield"])
            self.assertIn(honest, texts["energy-yield"])

    def test_the_domain_tells_when_the_boosted_peak_is_limited_by_the_ac_power(self):
        from pvharness.modules.energy_yield.production import domain
        from tests.unit.test_sizing_production import system
        self.assertFalse(domain.peak_limited(system(peak_dc_boost_kw=56)))
        self.assertTrue(domain.peak_limited(system(peak_dc_boost_kw=80)))


class AvailableAreaTableTest(unittest.TestCase):
    def test_the_table_shows_length_width_area_and_mounting_with_their_origin(self):
        for code, heading, head in (("en", "## Available area", ("Area length", "Area width", "Mounting type")),
                                    ("es", "## Área disponible", ("Longitud del área", "Ancho del área", "Tipo de montaje"))):
            _, _, texts = reports("ground-mounted", code)
            rows = "\n".join(table_after(texts["array-layout"], heading))
            for label in head:
                self.assertIn(label, rows)
            self.assertIn("60 m", rows)
            self.assertIn("12 m", rows)
            mounting = next(r for r in rows.splitlines() if head[2] in r)
            self.assertRegex(mounting, r"\| [^|]+ \| [^|]+ \| [^|]+ \|$")
            self.assertNotIn("{", rows)


class OptionalWindWordingTest(unittest.TestCase):
    def test_no_memo_names_wind_when_the_wind_study_is_not_issued(self):
        _, _, es = reports("ground-mounted", "es")
        _, _, en = reports("ground-mounted", "en")
        self.assertNotIn("viento, sombras", es["design-basis"])
        self.assertIn("implantación, sombras", es["design-basis"])
        self.assertNotIn("wind, shading", en["design-basis"])
        resultado = [l for l in es["array-layout"].splitlines() if l.startswith("El resultado final")][0]
        self.assertNotIn("viento", resultado)
        self.assertNotIn("wind", [l for l in en["array-layout"].splitlines() if l.startswith("The final result")][0])

    def test_wind_is_named_when_the_wind_study_runs(self):
        from pvharness.core import installation_clauses
        from collections import defaultdict
        from pvharness.core.registry import Registry
        for module, name, word in (("design-basis", "CLAUSE_WIND_STUDY", "viento"),
                                   ("array-layout", "CLAUSE_RESULT_CONSUMERS", "viento")):
            manifest = Registry.discover().get(module)
            with_wind, _ = installation_clauses.markers(manifest, None, "es", defaultdict(str), "on-grid",
                                                        (module, "wind-action"))
            without, _ = installation_clauses.markers(manifest, None, "es", defaultdict(str), "on-grid", (module,))
            self.assertIn(word, with_wind[name])
            self.assertNotIn(word, without[name])


class ScopeAndWordingTest(unittest.TestCase):
    def test_every_scope_list_says_what_the_memo_does_not_cover(self):
        for code, lead in (("es", "No comprende:"), ("en", "It does not include:")):
            _, _, texts = reports("ground-mounted", code)
            for module in ("array-layout", "electrical-design", "energy-yield"):
                scope = texts[module].split("\n", 0)[0]
                section = re.split(r"\n## (?:Alcance de la metodología|Scope of the methodology|Alcance|Scope)\n", scope)[1]
                self.assertIn(lead, section.split("\n- ")[0], module)

    def test_the_production_memo_says_de_la_memoria_and_names_obstacles_only_when_declared(self):
        _, _, ground = reports("ground-mounted", "es")
        self.assertIn("provienen de la memoria de recurso solar y geometría FV-MC-01", ground["energy-yield"])
        self.assertNotIn("obstáculos declarados", ground["energy-yield"])
        self.assertNotIn("provienen la memoria", ground["energy-yield"])

        def declare(data):
            data["obstacle_loss_pct"] = 1.5

        _, _, declared = reports("ground-mounted", "es", edit={"inputs/energy-yield.json": lambda d: declare(d["site"])})
        self.assertIn("provienen de la memoria de recurso solar y geometría FV-MC-01 (ángulo de incidencia y obstáculos declarados)",
                      declared["energy-yield"])

    def test_the_conclusion_about_the_alternatives_reads_as_a_sentence(self):
        for code, bad, good in (("es", "Entre las alternativas, en la opción", "la opción B, que "),
                                ("en", "Among the alternatives, in option", "option B: it ")):
            _, _, texts = reports("ground-mounted", code)
            self.assertNotIn(bad, texts["electrical-design"])
            self.assertIn(good, texts["electrical-design"])

    def test_council_demands_are_labelled_as_english_in_the_spanish_summary_only(self):
        self.assertIn("texto del consejo, en inglés", UNMET_DEMAND["es"])
        self.assertIn("texto del consejo, en inglés", UNVERIFIED_DEMAND["es"])
        self.assertNotIn("council", UNMET_DEMAND["en"])


if __name__ == "__main__":
    unittest.main()


class ExportCurtailmentTest(unittest.TestCase):
    def test_the_ground_example_declares_a_limit_and_shows_production_with_and_without_it(self):
        for code, limit, words in (("en", "40 kW", ("declared export limit is 40 kW", "are curtailed")),
                                   ("es", "40 kW", ("límite de inyección declarado es de 40 kW", "se recortan"))):
            published, texts, _ = outputs("ground-mounted", code)
            found = published["energy.curtailed"]
            self.assertEqual(found["limit_kw"], 40)
            self.assertGreaterEqual(found["kwh"], 0)  # the load takes most of the peak: little or nothing is cut
            self.assertAlmostEqual(found["with_limit_kwh"] + found["kwh"], found["without_limit_kwh"])
            self.assertAlmostEqual(found["without_limit_kwh"], published["production.annual"])
            for word in words:
                self.assertIn(word, texts["energy-yield"])
            self.assertIn(f"{found['kwh']:,.0f}".replace(",", "." if code == "es" else ","), texts["energy-yield"])

    def test_no_limit_declared_prints_nothing_and_publishes_nothing(self):
        def undeclare(data):
            data["grid"].pop("export_limit_kw")
            data["grid"].pop("export_response_s")
        published, texts, _ = outputs("ground-mounted", "en", {"inputs/design-basis.json": undeclare})
        self.assertNotIn("energy.curtailed", published)
        self.assertNotIn("inverter.export_curtailment", published)
        self.assertNotIn("curtailed", texts["energy-yield"])

    def test_other_examples_keep_the_open_matter_and_no_curtailment(self):
        for example in ("commercial-flat-roof", "ground-tracker"):
            published, _, _ = outputs(example)
            self.assertNotIn("energy.curtailed", published)

    def test_a_limit_above_the_peak_output_curtails_nothing(self):
        def high(data):
            data["grid"]["export_limit_kw"] = 500
        published, _, _ = outputs("ground-mounted", "en", {"inputs/design-basis.json": high})
        self.assertEqual(published["energy.curtailed"]["kwh"], 0)

    def test_a_lower_limit_curtails_more(self):
        def limit(value):
            return {"inputs/design-basis.json": lambda data: data["grid"].update(export_limit_kw=value)}
        low = outputs("ground-mounted", "en", limit(20))[0]["energy.curtailed"]["kwh"]
        high = outputs("ground-mounted", "en", limit(50))[0]["energy.curtailed"]["kwh"]
        self.assertGreater(low, high)


class SensitivityTableTest(unittest.TestCase):
    def test_the_table_has_a_row_per_unit_count_and_marks_the_adopted_configuration(self):
        published, texts, _ = outputs("ground-mounted", "en")
        section = texts["electrical-design"].split("## Sensitivity to the DC/AC ratio", 1)[1].split("\n## ", 1)[0]
        rows = [line for line in section.splitlines() if line.startswith("|")][2:]
        self.assertGreaterEqual(len(rows), 1)  # 40 kW units: every target ratio leads to the adopted 2 units
        self.assertEqual(sum("Adopted" in r.split("|")[-2] for r in rows), 1)
        marked = next(r for r in rows if r.split("|")[-2].strip() == "Adopted")
        self.assertIn(f"{published['inverter.dc_ac_ratio']:.2f}", marked)
        self.assertIn("underestimates the clipping at the peaks", texts["electrical-design"])

    def test_the_spanish_memo_has_the_table_and_the_caveat(self):
        _, texts, _ = outputs("ground-mounted", "es")
        self.assertIn("## Sensibilidad a la relación DC/AC", texts["electrical-design"])
        self.assertIn("subestima el recorte en los picos", texts["electrical-design"])

    def test_the_ratios_come_from_the_parameters(self):
        from pvharness.modules.electrical_design.inverter import parameters
        from tests.support import raw_inputs, raw_part
        raw = raw_part("inverter")
        self.assertEqual(parameters.parse(raw).sensitivity_ratios, parameters.DEFAULT_SENSITIVITY_RATIOS)
        raw["sensitivity_ratios"] = [1.0, 1.5]
        self.assertEqual(parameters.parse(raw).sensitivity_ratios, (1.0, 1.5))
        for wrong in ([1.3, 1.1], [3.0], [], [1.1, 1.1], ["1.1"]):
            raw["sensitivity_ratios"] = wrong
            with self.assertRaises(Exception):
                parameters.parse(raw)

    def test_rows_reuse_the_comparison_evaluation_and_share_unit_counts(self):
        from pvharness.modules.electrical_design.inverter import domain
        from tests.unit.test_inverter_selection import GENERATOR, MONTH, PLANE
        from pvharness.modules.electrical_design.inverter import parameters
        from tests.support import raw_inputs, raw_part
        p = parameters.parse(raw_part("inverter"))
        study = domain.run(p, PLANE, (MONTH,) * 12, GENERATOR)
        rows = study.sensitivity
        units = [r.evaluation.configuration.units for r in rows]
        self.assertEqual(len(units), len(set(units)))
        adopted = [r for r in rows if r.adopted]
        self.assertEqual(len(adopted), 1)
        self.assertIs(adopted[0].evaluation, study.chosen)
        for row in rows:
            self.assertAlmostEqual(row.evaluation.ratio, row.evaluation.dc_kwp / row.evaluation.ac_kw)
            for target in row.targets:
                self.assertLessEqual(abs(row.evaluation.dc_kwp / target - row.evaluation.ac_kw),
                                     row.evaluation.configuration.inverter.value("pac_nom_kw") / 2 + 1e-9)

    def test_curtailment_is_zero_without_a_limit_and_grows_as_the_limit_falls(self):
        from pvharness.modules.electrical_design.inverter import domain, parameters
        from tests.support import raw_inputs, raw_part
        from tests.unit.test_inverter_selection import GENERATOR, MONTH, PLANE
        p = parameters.parse(raw_part("inverter"))
        free = domain.run(p, PLANE, (MONTH,) * 12, GENERATOR).chosen.nominal
        tight = domain.run(p, PLANE, (MONTH,) * 12, GENERATOR, 10).chosen.nominal
        self.assertEqual(free.curtailed_kwh, 0)
        self.assertGreater(tight.curtailed_kwh, 0)
        self.assertAlmostEqual(tight.energy_kwh, free.energy_kwh)
