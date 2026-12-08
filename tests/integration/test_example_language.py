"""The English documents of every example hold no Spanish, and invented data claims no real source."""
import re
import tempfile
import unittest

from pvharness.core.project import home
from pvharness.core.pipeline import Pipeline
from pvharness.core.project import Project
from pvharness.core.registry import Registry
from tests.integration.test_examples import EXAMPLES, SyntheticTransport, run

ACCENTED = re.compile(r"[áéíóúñÁÉÍÓÚÑ¿¡]")
STOPWORDS = re.compile(r"\b(de ejemplo|del|para el|para la|los|las|con|una|sintéticos?|Cliente|Provincia|País)\b")
DATABASE_CLAIMS = ("MRcalc", "Joint Research Centre", "(JRC)", "satellite database", "base satelital")


def reports(name, language, temp):
    pipeline, results = run(name, language, temp)
    return {r.module_id: (pipeline.build / r.module_id / "report.md").read_text(encoding="utf-8") for r in results}


class EnglishExamplesTest(unittest.TestCase):
    def test_no_example_leaves_spanish_in_its_english_reports(self):
        for name in sorted(p.name for p in EXAMPLES.iterdir() if (home(p) / "project.json").exists()):
            with tempfile.TemporaryDirectory() as temp:
                for module_id, text in reports(name, "en", temp).items():
                    prose = re.sub(r"\$[^$]*\$", "", text)
                    for line in prose.splitlines():
                        self.assertIsNone(ACCENTED.search(line), f"{name}/{module_id}: {line[:120]}")
                        self.assertIsNone(STOPWORDS.search(line), f"{name}/{module_id}: {line[:120]}")


class SyntheticSourceTest(unittest.TestCase):
    def test_invented_data_claims_no_database_in_either_language(self):
        for language, said in (("en", "synthetic"), ("es", "sintética")):
            with tempfile.TemporaryDirectory() as temp:
                text = reports("carport", language, temp)["solar-resource"]
            self.assertIn(said, text)
            for claim in DATABASE_CLAIMS:
                self.assertNotIn(claim, text, f"{language}: {claim}")

    def test_declared_real_data_keeps_its_source(self):
        with tempfile.TemporaryDirectory() as temp:
            import shutil
            from pathlib import Path
            from pvharness.core.storage import read_json, write_json
            target = Path(temp) / "p"
            shutil.copytree(EXAMPLES / "carport", target)
            project = read_json(home(target) / "project.json")
            project["synthetic_data"] = False
            write_json(home(target) / "project.json", project)
            pipeline = Pipeline(Project.load(target), Registry.discover(), draw_figures=False,
                                transport=SyntheticTransport(), report_language="en")
            pipeline.run()
            text = (pipeline.build / "solar-resource" / "report.md").read_text(encoding="utf-8")
            self.assertIn("Joint Research Centre", text)
