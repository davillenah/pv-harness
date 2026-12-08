"""The project file and the inputs are internal: they live in the hidden folder, and an old project can be moved there."""
import tempfile
import unittest
from pathlib import Path

from pvharness.core import migration, publishing
from pvharness.core.errors import ProjectError
from pvharness.core.hidden import INTERNAL
from pvharness.core.project import Project, home
from pvharness.core.storage import read_json, write_json


def old_project(directory):
    write_json(directory / "project.json", dict(id="old", discipline="photovoltaic", modules=["m"], publish={}))
    write_json(directory / "inputs" / "m.json", {"a": 1})
    write_json(directory / "questionnaire" / "questions.json", [])
    (directory / "questionnaire" / "cuestionario.html").write_text("<html>", encoding="utf-8")
    (directory / "pending-data.md").write_text("pending", encoding="utf-8")


class HiddenLayoutTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.directory = Path(self.tmp.name).resolve()

    def test_an_old_project_still_loads_from_the_files_in_view(self):
        old_project(self.directory)
        self.assertEqual(home(self.directory), self.directory)
        self.assertEqual(Project.load(self.directory).inputs_path("m"), self.directory / "inputs" / "m.json")

    def test_migration_moves_the_project_file_inputs_and_questionnaire_data(self):
        old_project(self.directory)
        moved = migration.migrate(self.directory)
        self.assertEqual(moved, ["project.json", "inputs", "pending-data.md", "questionnaire/questions.json"])
        self.assertEqual(sorted(p.name for p in self.directory.iterdir()), [INTERNAL])
        project = Project.load(self.directory)
        self.assertEqual(read_json(project.inputs_path("m")), {"a": 1})
        self.assertEqual(project.home, self.directory / INTERNAL)

    def test_migration_never_overwrites_and_needs_a_project_file_in_view(self):
        with self.assertRaises(ProjectError):
            migration.migrate(self.directory)
        old_project(self.directory)
        write_json(self.directory / INTERNAL / "inputs" / "x.json", {})
        with self.assertRaises(ProjectError):
            migration.migrate(self.directory)
        self.assertTrue((self.directory / "inputs" / "m.json").is_file())

    def test_a_project_that_delivers_writes_the_report_in_view_and_one_that_does_not_writes_nothing(self):
        build = self.directory / "build"
        (build / "assets").mkdir(parents=True)
        (build / "report.md").write_text("report", encoding="utf-8")
        (build / "assets" / "fig.svg").write_text("<svg/>", encoding="utf-8")
        write_json(self.directory / INTERNAL / "project.json", dict(id="d", discipline="photovoltaic", modules=["m"],
                                                                    deliver=True))
        project = Project.load(self.directory)
        written = publishing.publish(project, "m", build, self.directory / "t.md", "es", ("05_Sombras", "FV-MC-05"))
        self.assertEqual(written, [self.directory / "05_Sombras" / "FV-MC-05.md"])
        self.assertTrue((self.directory / "05_Sombras" / "assets" / "fig.svg").is_file())
        write_json(self.directory / INTERNAL / "project.json", dict(id="d", discipline="photovoltaic", modules=["m"]))
        self.assertEqual(publishing.publish(Project.load(self.directory), "m", build, self.directory / "t.md", "es",
                                            ("x", "y")), [])


if __name__ == "__main__":
    unittest.main()
