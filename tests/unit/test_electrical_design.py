"""The integrated electrical design (part of FV-MC-02) replaces the inverter, DC, earthing and AC memos with one memo."""
import re
import tempfile
import unittest
from pathlib import Path

from pvharness.core import language
from pvharness.core.errors import ParameterError
from pvharness.core.registry import Registry
from pvharness.core.storage import read_json
from pvharness.modules.electrical_design import presenter
from pvharness.modules.electrical_design.module import PARTS, ElectricalDesignModule
from tests.integration.test_examples import EXAMPLES, run

OLD_MEMOS = ("inverter-selection", "dc-design", "earthing-protection", "ac-design")


class ManifestTest(unittest.TestCase):
    def test_one_module_replaces_the_four_memos(self):
        registry = Registry.discover()
        self.assertIn("electrical-design", registry.ids())
        for old in OLD_MEMOS:
            self.assertNotIn(old, registry.ids())

    def test_nothing_the_parts_publish_to_each_other_is_required_from_outside(self):
        manifest = Registry.discover().get("electrical-design")
        self.assertFalse(set(manifest.requires) & set(manifest.publishes))
        self.assertEqual(manifest.delivery["es"][1], "FV-MC-02_Diseno_Electrico_Integral_CC_CA")


class InputsTest(unittest.TestCase):
    def raw(self):
        return read_json(EXAMPLES / "ground-mounted" / ".pvharness" / "inputs" / "electrical-design.json")

    def test_each_part_reads_its_own_section(self):
        parsed = ElectricalDesignModule().parse(self.raw())
        self.assertEqual(set(parsed.parts), {part.name for part in PARTS})

    def test_a_missing_or_unknown_section_is_named(self):
        raw = self.raw()
        del raw["earthing"]
        with self.assertRaisesRegex(ParameterError, "earthing"):
            ElectricalDesignModule().parse(raw)
        with self.assertRaisesRegex(ParameterError, "unknown sections extra"):
            ElectricalDesignModule().parse(dict(self.raw(), extra={}))


class SummaryTest(unittest.TestCase):
    def test_a_failed_check_is_named_with_its_stage(self):
        checks = [presenter.Check("dc", "drop", "2,1 %", "≤ 1,5 %", "fail"),
                  presenter.Check("earthing", "resistance", "-", "≤ 1666 Ω", "site")]
        with language.use("es"):
            shown = presenter.Presenter.__new__(presenter.Presenter)
            shown.checks = checks
            shown.words = read_json(Path(presenter.__file__).parent / "words.es.json")
            markers = shown.markers()
        self.assertIn("**NO CUMPLE**", markers["SUMMARY_TABLE"])
        self.assertIn("**A VERIFICAR EN OBRA**", markers["SUMMARY_TABLE"])
        self.assertIn("CC: Caída de tensión máxima", markers["SUMMARY_VERDICT"])


class OpenSectionsTest(unittest.TestCase):
    """A section without a calculation method says so, is a row of the summary and stops the issue of the memo."""

    def test_every_open_section_has_its_text_row_and_open_matter_in_both_languages(self):
        for code, status in (("es", "ABIERTA"), ("en", "OPEN")):
            with language.use(code):
                found = presenter.words()
                rows = presenter.open_checks(found)
                matters = presenter.open_matters()
            with self.subTest(language=code):
                self.assertEqual([c.item for c in rows], list(presenter.OPEN))
                self.assertTrue(all(c.status == "open" and c.value == "-" for c in rows))
                self.assertEqual(found["status"]["open"], status)
                self.assertEqual(len(matters), len(presenter.OPEN))
                for topic in presenter.OPEN:
                    self.assertIn(found["open"][topic]["stage"], found["stages"])

    def test_the_verdict_counts_the_open_checks_apart(self):
        shown = presenter.Presenter.__new__(presenter.Presenter)
        with language.use("es"):
            shown.words = presenter.words()
            shown.checks = [presenter.Check("dc", "drop", "1 %", "≤ 1,5 %", "pass")] + presenter.open_checks(shown.words)
            verdict = shown.markers()["SUMMARY_VERDICT"]
        self.assertIn("Las 1 verificaciones", verdict)
        self.assertIn(f"{len(presenter.OPEN)} quedan abiertas", verdict)


class UtilisationFigureTest(unittest.TestCase):
    def test_only_numeric_checks_are_drawn_and_a_figure_is_saved(self):
        with language.use("en"), tempfile.TemporaryDirectory() as temp:
            said = presenter.words()
            checks = [presenter.Check("dc", "drop", "1 %", "≤ 1.5 %", "pass", 1 / 1.5),
                      presenter.Check("ac", "drop", "2 %", "≤ 1 %", "fail", 2.0)] + presenter.open_checks(said)
            from pvharness.modules.electrical_design import figures
            path = figures.utilisation(checks, said, Path(temp))
            self.assertTrue(Path(path).is_file())


class ExampleTest(unittest.TestCase):
    def test_the_memo_is_complete_in_both_languages_and_the_values_do_not_change(self):
        for code, summary, passed in (("es", "# Cuadro resumen general de verificaciones", "**CUMPLE**"),
                                      ("en", "# General summary of checks", "**PASS**")):
            with tempfile.TemporaryDirectory() as temp:
                pipeline, reports = run("ground-mounted", code, temp)
                text = (pipeline.build / "electrical-design" / "report.md").read_text(encoding="utf-8")
                values = {k: v for r in reports for k, v in r.envelope.values().items()}
            with self.subTest(language=code):
                self.assertNotIn("@@", text)
                self.assertIn(summary, text)
                self.assertIn(passed, text)
                parts = re.findall(r"^## Part[e]? (I|II|III|IV|V|VI)\. ", text, re.M)
                self.assertEqual(parts, ["I", "II", "III", "IV", "V", "VI"])
                self.assertEqual((values["inverter.units"], values["dc.section"], values["ac.feeder"]["breaker_a"]),
                                 (2, 16, 80))
                self.assertEqual(values["earthing.system"], "TT")
                self.assertIn("limit_utilisation.png", text)
                memo = next(r for r in reports if r.module_id == "electrical-design")
                # the example declares the data of the short-circuit check: that section is calculated, not open
                self.assertEqual(sum("open check" in b or "verificación abierta" in b for b in memo.blockers),
                                 len(presenter.OPEN) - 1)
                self.assertIn("$I^2t \\leq k^2 S^2$", text)


if __name__ == "__main__":
    unittest.main()
