import tempfile
import textwrap
import unittest
from pathlib import Path

from pvharness.core.project import home
from pvharness.core.errors import FeedbackError, HarnessError
from pvharness.core.feedback import DesignLedger, Proposal
from pvharness.core.pipeline import Pipeline
from pvharness.core.project import Project
from pvharness.core.registry import Registry
from pvharness.core.storage import read_json, write_json
from tests.support import ReplayTransport, copy_project, edit_json

REVIEWER = """
from pvharness.contracts.envelope import Output
from pvharness.core.feedback import Proposal
from pvharness.core.module import Module


class Reviewer(Module):
    def parse(self, raw):
        return raw

    def compute(self, parameters, requirements):
        return requirements["array.tilt"]

    def outputs(self, parameters, results):
        return [Output("review.tilt", results, "deg")]

    def markers(self, parameters, results):
        return {"TILT": str(results)}

    def serialize(self, parameters, results):
        return {"tilt": results}

    def proposals(self, parameters, results):
        wanted = parameters["wanted_tilt"]
        if parameters.get("oscillate"):
            wanted = 20 if results == 10 else 10
        return [Proposal("solar-resource", "array.tilt", wanted, "test review")]
"""


class FeedbackTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        temp = Path(directory.name)
        self.directory = copy_project(temp)
        package = temp / "addons" / "review_addon_plugin"
        package.mkdir(parents=True)
        (package / "__init__.py").write_text("", encoding="utf-8")
        (package / "module.py").write_text(textwrap.dedent(REVIEWER), encoding="utf-8")
        (package / "template.es.md").write_text("@@TILT@@", encoding="utf-8")
        write_json(package / "manifest.json", {
            "id": "review-addon", "version": "1.0.0", "title": "Review", "template": "template.es.md",
            "entry_point": "review_addon_plugin.module:Reviewer", "requires": ["array.tilt"],
            "publishes": ["review.tilt"]})
        edit_json(home(self.directory) / "project.json", lambda d: d.update(
            modules=d["modules"] + ["review-addon"], plugin_directories=["../addons"]))

    def run_with(self, **review):
        write_json(home(self.directory) / "inputs" / "review-addon.json", review)
        project = Project.load(self.directory)
        return Pipeline(project, Registry.discover(*project.plugin_directories), draw_figures=False,
                        transport=ReplayTransport()).run()

    def test_later_study_changes_the_first_one_and_everything_reruns(self):
        reports = {r.module_id: r for r in self.run_with(wanted_tilt=30)}
        self.assertEqual(reports["solar-resource"].envelope.values()["array.tilt"], 30)
        self.assertEqual(reports["review-addon"].envelope.values()["review.tilt"], 30)
        self.assertEqual(read_json(home(self.directory) / "inputs" / "solar-resource.json")["array"]["tilt"], 30)
        history = read_json(self.directory / "decisions.json")
        self.assertEqual((history[0]["previous"], history[0]["value"], history[0]["requested_by"]),
                         (10.0, 30, "review-addon"))

    def test_nothing_changes_when_the_proposal_is_already_met(self):
        self.run_with(wanted_tilt=10)
        self.assertFalse((self.directory / "decisions.json").exists())

    def test_oscillation_is_detected(self):
        with self.assertRaisesRegex(FeedbackError, "converge"):
            self.run_with(wanted_tilt=0, oscillate=True)

    def test_unknown_parameter(self):
        ledger = DesignLedger(Project.load(self.directory))
        with self.assertRaisesRegex(FeedbackError, "unknown parameter"):
            ledger.pending([("x", Proposal("solar-resource", "array.nothing", 1, "r"))])

    def test_conflicting_requests(self):
        ledger = DesignLedger(Project.load(self.directory))
        with self.assertRaisesRegex(FeedbackError, "different values"):
            ledger.pending([("a", Proposal("solar-resource", "array.tilt", 20, "r")),
                            ("b", Proposal("solar-resource", "array.tilt", 25, "r"))])


class PublishingTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.directory = copy_project(directory.name)

    def run_publishing(self, target):
        edit_json(home(self.directory) / "project.json",
                  lambda d: d.update(publish={"solar-resource": {"report": target}}))
        project = Project.load(self.directory)
        Pipeline(project, Registry.discover(), draw_figures=False, transport=ReplayTransport()).run()

    def test_report_is_copied_to_the_owner_document(self):
        self.run_publishing("../docs/memo.md")
        self.assertIn("kWh", (self.directory.parent / "docs" / "memo.md").read_text(encoding="utf-8"))

    def test_templates_are_protected(self):
        with self.assertRaisesRegex(HarnessError, "template"):
            self.run_publishing("../Plantilla-memo.md")


if __name__ == "__main__":
    unittest.main()
