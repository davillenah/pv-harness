"""An old project receives the wording added to the harness since it was made; its values are never touched."""
import shutil
import tempfile
import unittest
from pathlib import Path

from pvharness.core import migration, scaffold
from pvharness.core.project import Project
from pvharness.core.storage import read_json, write_json

EXAMPLE = Path(__file__).resolve().parents[2] / "examples" / "ground-mounted"


class WordingTest(unittest.TestCase):
    def test_blank_wording_comes_from_the_model_and_nothing_else_does(self):
        current = {"a": None, "output_text": {"t": "", "u": "mine", "v": [None, ""]}, "s": {"output_text": {}}}
        model = {"a": 5, "b": 6, "output_text": {"t": "T", "u": "U", "v": ["x", "y"], "w": "W"}, "s": {"output_text": {"z": "Z"}}}
        filled, count = scaffold.fill_wording(current, model)
        self.assertEqual(filled, {"a": None, "output_text": {"t": "T", "u": "mine", "v": ["x", "y"], "w": "W"},
                                  "s": {"output_text": {"z": "Z"}}})
        self.assertEqual(count, 4)


class ProjectWordingTest(unittest.TestCase):
    def test_a_blank_text_of_a_project_is_filled_from_the_example(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "p"
            shutil.copytree(EXAMPLE / ".pvharness" / "inputs", target / ".pvharness" / "inputs")
            shutil.copy(EXAMPLE / ".pvharness" / "project.json", target / ".pvharness" / "project.json")
            file = Project.inputs_file(target, "solar-resource")
            data = read_json(file)
            key = next(iter(data["output_text"]))
            original, data["output_text"][key] = data["output_text"][key], ""
            data["latitude_kept"] = 1
            write_json(file, data)
            filled = migration.fill_new_wording(target, EXAMPLE)
            self.assertEqual(filled, {".pvharness/inputs/solar-resource.json": 1})
            after = read_json(file)
            self.assertEqual((after["output_text"][key], after["latitude_kept"]), (original, 1))
            self.assertEqual(migration.fill_new_wording(target, EXAMPLE), {})


if __name__ == "__main__":
    unittest.main()
