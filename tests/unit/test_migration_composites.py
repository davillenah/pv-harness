"""An old project keeps working: the input files of the modules merged into a composite become its sections."""
import tempfile
import unittest
from pathlib import Path

from pvharness.core import migration
from pvharness.core.errors import ProjectError
from pvharness.core.hidden import INTERNAL
from pvharness.core.storage import read_json, write_json

OLD = ["design-basis", "site-losses", "row-shading", "inverter-selection", "dc-design", "earthing-protection",
       "ac-design", "sizing-production", "economic-evaluation"]


class MergeCompositesTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.directory = Path(self.temp.name)
        self.hidden = self.directory / INTERNAL
        write_json(self.hidden / "project.json", {"id": "x", "modules": OLD})
        for old in ("inverter-selection", "dc-design", "earthing-protection", "ac-design", "site-losses",
                    "row-shading", "sizing-production"):
            write_json(self.hidden / "inputs" / f"{old}.json", {"name": old})
        write_json(self.hidden / "inputs" / "i18n" / "en" / "dc-design.json", {"note": "dc"})

    def tearDown(self):
        self.temp.cleanup()

    def test_the_files_become_sections_and_the_ids_one_composite(self):
        merged = migration.merge_composites(self.directory)
        self.assertIn("inputs/dc-design.json", merged)
        inputs = self.hidden / "inputs"
        self.assertEqual(read_json(inputs / "electrical-design.json")["dc"], {"name": "dc-design"})
        self.assertEqual(read_json(inputs / "energy-yield.json")["production"], {"name": "sizing-production"})
        self.assertEqual(read_json(inputs / "i18n" / "en" / "electrical-design.json"), {"dc": {"note": "dc"}})
        self.assertFalse((inputs / "dc-design.json").exists())
        self.assertEqual(read_json(self.hidden / "project.json")["modules"],
                         ["design-basis", "energy-yield", "electrical-design", "economic-evaluation"])

    def test_an_up_to_date_project_is_left_alone(self):
        migration.merge_composites(self.directory)
        self.assertEqual(migration.merge_composites(self.directory), [])

    def test_nothing_is_overwritten(self):
        write_json(self.hidden / "inputs" / "electrical-design.json", {})
        with self.assertRaises(ProjectError):
            migration.merge_composites(self.directory)


if __name__ == "__main__":
    unittest.main()
