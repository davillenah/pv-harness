"""Invented example projects, one per kind of installation: what the harness can do for each is stated here."""
import shutil
import tempfile
import unittest
from pathlib import Path

from pvharness.core.pipeline import Pipeline
from pvharness.core.project import Project
from pvharness.core.registry import Registry
from pvharness.core.simulation import simulate
from pvharness.core.storage import read_json

EXAMPLES = Path(__file__).resolve().parents[2] / "examples"
BASE = {"solar-resource", "module-selection", "array-layout"}
EXPECTED = {  # example: (modules calculated, modules without a method)
    "residential-pitched-roof": (BASE, {"shading"}),
    "commercial-flat-roof": ({"solar-resource"}, {"module-selection", "array-layout", "shading"}),
    "ground-mounted": ({"solar-resource"}, {"module-selection", "array-layout", "shading"}),
    "carport": (BASE, {"shading"}),
    "rural-off-grid-roof": (BASE | {"energy-storage"}, set()),
}


class SyntheticTransport:
    """Invented radiation series answering in place of the external service."""

    def __init__(self):
        self.data = read_json(EXAMPLES / "synthetic-radiation.json")

    def get_json(self, url):
        return self.data["horizontal" if "angle=0&" in url else "plane"]


def run(name, language, directory):
    target = Path(directory) / name
    shutil.copytree(EXAMPLES / name, target, ignore=shutil.ignore_patterns(".pvharness", "simulaciones", "simulations"))
    pipeline = Pipeline(Project.load(target), Registry.discover(), draw_figures=False,
                        transport=SyntheticTransport(), report_language=language)
    return pipeline, pipeline.run()


class ExampleSimulationTest(unittest.TestCase):
    def test_a_simulation_states_what_was_not_calculated(self):
        with tempfile.TemporaryDirectory() as temp:
            target = Path(temp) / "project"
            shutil.copytree(EXAMPLES / "ground-mounted", target)
            done = simulate(Project.load(target), Registry.discover(), draw_figures=False,
                            transport=SyntheticTransport())
            summary = (done.directory / "LEEME.md").read_text(encoding="utf-8")
            self.assertIn("No hay método", summary)
            self.assertFalse((done.directory / "03_Implantacion_y_Layout").exists())
            self.assertIn("mounting ground", (done.directory / ".pvharness" / "council" / "brief.md")
                          .read_text(encoding="utf-8"))


class ExampleProjectsTest(unittest.TestCase):
    def test_every_example_is_listed(self):
        found = {p.name for p in EXAMPLES.iterdir() if p.is_dir()}
        self.assertEqual(found, set(EXPECTED))

    def test_each_installation_gets_only_the_documents_that_have_a_method(self):
        for name, (calculated, without) in EXPECTED.items():
            for language in ("es", "en"):
                with self.subTest(example=name, language=language), tempfile.TemporaryDirectory() as temp:
                    pipeline, reports = run(name, language, temp)
                    self.assertEqual({r.module_id for r in reports}, calculated)
                    self.assertEqual(set(pipeline.skipped), without)
                    status = read_json(pipeline.build / "status.json")
                    self.assertEqual(status["state"], "draft")
                    self.assertTrue(without <= set(status["blockers"]))
                    for module_id in calculated:
                        self.assertNotIn("@@", (pipeline.build / module_id / "report.md").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
