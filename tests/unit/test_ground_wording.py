import re
import tempfile
import unittest
from pathlib import Path

from tests.integration.test_examples import run
from tests.support import ROOT

MODULES = ROOT / "src" / "pvharness" / "modules"
WORDING = {"es": "redacción del documento supone otra instalación", "en": "wording of the document assumes another installation"}
GROUND_MODULES = ("module-fit", "module-selection", "array-layout")


def reports(example, code):
    with tempfile.TemporaryDirectory() as temp:
        _, done = run(example, code, temp)
        texts = {p.parent.name: p.read_text(encoding="utf-8") for p in Path(temp).rglob("report.md")}
        return texts, {r.module_id: r.blockers for r in done}


class ExportInverterMemoTest(unittest.TestCase):
    def test_an_exporting_project_claims_no_zero_export_limitation(self):
        claims = {"es": ("limitación actúa", "recorta", "sin exportación"), "en": ("limitation also acts", "curtailed", "without export")}
        for code in ("es", "en"):
            texts, _ = reports("ground-mounted", code)
            for claim in claims[code]:
                self.assertNotIn(claim, texts["electrical-design"], f"{code}: {claim}")


class GroundWordingTest(unittest.TestCase):
    def test_the_ground_example_has_wording_for_fit_selection_and_layout(self):
        for code in ("es", "en"):
            texts, blockers = reports("ground-mounted", code)
            for module in GROUND_MODULES:
                self.assertFalse([b for b in blockers[module] if WORDING[code] in b], f"{code} {module}")
            layout = texts["array-layout"]
            for fixed in ("Structure length", "Longitud de la estructura", "single row", "una sola fila", "Rail segments of"):
                self.assertNotIn(fixed, layout)
            self.assertRegex(layout, r"\b4 (rows|filas)\b")

    def test_a_pitched_roof_keeps_its_structure_wording_and_open_matter(self):
        texts, blockers = reports("residential-pitched-roof", "en")
        self.assertIn("Structure length", texts["array-layout"])
        self.assertIn("arranged in 2 rows along the structure", texts["array-layout"])
        self.assertTrue([b for b in blockers["array-layout"] if WORDING["en"] in b])


class MemoReferencesTest(unittest.TestCase):
    def test_templates_do_not_cite_memos_a_project_may_lack(self):
        absent = {"array_layout": r"FV-MC-04", "economic_evaluation": r"FV-MC-04", "energy_yield": r"FV-MC-10|PV-CR-10"}  # FV-MC-01 is always issued
        for module, pattern in absent.items():
            for code in ("es", "en"):
                text = (MODULES / module / f"template.{code}.md").read_text(encoding="utf-8")
                self.assertIsNone(re.search(pattern, text), f"{module} {code}")


if __name__ == "__main__":
    unittest.main()


class FigureMarkupTest(unittest.TestCase):
    def test_no_doubled_braces_outside_math_in_the_figure_blocks_of_the_rows_study(self):
        for code in ("es", "en"):
            words = (ROOT / "src" / "pvharness" / "modules" / "energy_yield" / "rows" / f"words.{code}.json").read_text(encoding="utf-8")
            self.assertNotIn("{{", words)
