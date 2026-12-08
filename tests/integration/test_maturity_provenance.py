import shutil
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path

from pvharness.core.pipeline import Pipeline
from pvharness.core.project import Project, home
from pvharness.core.registry import Registry
from tests.integration.test_examples import EXAMPLES, SyntheticTransport


def run(target, registry=None):
    pipeline = Pipeline(Project.load(target), registry or Registry.discover(), draw_figures=False,
                        transport=SyntheticTransport())
    reports = {r.module_id: r for r in pipeline.run()}
    return reports["module-fit"].blockers, reports["module-fit"].warnings


class MaturityAndProvenanceTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.target = Path(self.temp.name) / "project"
        shutil.copytree(EXAMPLES / "ground-tracker", self.target, ignore=shutil.ignore_patterns("build", "cache"))

    def tearDown(self):
        self.temp.cleanup()

    def test_the_example_declares_the_origin_of_its_critical_inputs(self):
        blockers, warnings = run(self.target)
        self.assertEqual([b for b in blockers if "provenance" in b], [])
        self.assertEqual([w for w in warnings if "provenance" in w], [])

    def test_a_critical_input_without_origin_is_an_open_matter(self):
        (home(self.target) / "inputs" / "provenance" / "module-fit.json").unlink()
        blockers, _ = run(self.target)
        self.assertTrue(any("candidates.0.pmax_w" in b and "provenance" in b for b in blockers))

    def test_a_module_not_in_production_is_an_open_matter(self):
        registry = Registry.discover()
        registry._manifests["module-fit"] = replace(registry.get("module-fit"), maturity="draft")
        blockers, _ = run(self.target, registry)
        self.assertTrue(any("module-fit is draft" in b for b in blockers))


if __name__ == "__main__":
    unittest.main()
