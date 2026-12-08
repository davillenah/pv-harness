from pvharness.core.project import home
import tempfile
import unittest

from pvharness.core.pipeline import Pipeline
from pvharness.core.project import Project
from pvharness.core.registry import Registry
from pvharness.core.storage import read_json
from tests.support import ReplayTransport, copy_project, edit_json


class WindFeedbackTest(unittest.TestCase):
    """The wind study changes the tilt defined in the first memo and the whole pipeline follows."""

    def test_admissible_higher_tilt_is_applied_from_the_first_memo(self):
        with tempfile.TemporaryDirectory() as temp:
            directory = copy_project(temp)

            def strong_module(data):
                for candidate in data["candidates"]:
                    if candidate["id"] == "M-02":
                        candidate.update(rear_test_load_pa=9000, front_test_load_pa=9000)

            edit_json(home(directory) / "inputs" / "module-fit.json", strong_module)
            edit_json(home(directory) / "inputs" / "wind-action.json",
                      lambda d: d["tilt_policy"].update(max_structure_uplift_kn=1000))
            transport = ReplayTransport()
            reports = {r.module_id: r for r in Pipeline(Project.load(directory), Registry.discover(),
                                                        draw_figures=False, transport=transport).run()}
            self.assertEqual(reports["solar-resource"].envelope.values()["array.tilt"], 30.0)
            self.assertEqual(read_json(directory / "decisions.json")[0]["requested_by"], "wind-action")
            self.assertTrue([u for u in transport.requests if "angle=30" in u])
            self.assertIn("30°", (directory / ".pvharness" / "build" / "wind-action" / "report.md").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
