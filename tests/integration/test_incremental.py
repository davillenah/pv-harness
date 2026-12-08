"""A change recalculates what depends on it, in order, and nothing else."""
import shutil
import tempfile
import unittest
from pathlib import Path

from pvharness.core.project import home
from pvharness.core.pipeline import Pipeline
from pvharness.core.project import Project
from pvharness.core.registry import Registry
from pvharness.core.storage import read_json
from tests.integration.test_examples import EXAMPLES, SyntheticTransport
from tests.support import edit_json

TRACKER = ("solar-resource", "design-basis", "module-fit", "module-selection", "tracker-geometry", "inverter-selection")


def run(target, force=False, language="es"):
    pipeline = Pipeline(Project.load(target), Registry.discover(), draw_figures=False, transport=SyntheticTransport(),
                        report_language=language, force=force)
    reports = pipeline.run()
    return pipeline, reports


class IncrementalRunTest(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        self.target = Path(self.folder.name) / "ground-tracker"
        shutil.copytree(EXAMPLES / "ground-tracker", self.target)

    def test_the_first_run_calculates_everything_and_the_second_nothing(self):
        first, _ = run(self.target)
        self.assertEqual(first.recalculated, list(TRACKER))
        second, _ = run(self.target)
        self.assertEqual(second.recalculated, [])
        self.assertEqual(second.reused, list(TRACKER))

    def test_a_change_reaches_exactly_the_studies_that_read_what_changed(self):
        run(self.target)
        edit_json(home(self.target) / "inputs" / "solar-resource.json", lambda d: d["array"].update(albedo=0.3))
        pipeline, _ = run(self.target)  # neither the module fit nor the selection reads the albedo
        self.assertEqual(pipeline.recalculated, ["solar-resource", "tracker-geometry", "inverter-selection"])
        self.assertEqual(pipeline.reused, ["design-basis", "module-fit", "module-selection"])

    def test_a_change_of_the_catalogue_reaches_the_fit_and_what_reads_it_but_not_the_site(self):
        run(self.target)
        edit_json(home(self.target) / "inputs" / "module-fit.json", lambda d: d["candidates"][0].update(weight_kg=30.0))
        pipeline, _ = run(self.target)
        self.assertEqual(pipeline.reused[:2], ["solar-resource", "design-basis"])
        self.assertEqual(pipeline.recalculated[:2], ["module-fit", "module-selection"])

    def test_a_change_of_the_tilt_reaches_every_study_that_reads_it(self):
        run(self.target)
        edit_json(home(self.target) / "inputs" / "solar-resource.json", lambda d: d["array"].update(tilt=5.0))
        pipeline, _ = run(self.target)
        self.assertEqual(pipeline.recalculated, ["solar-resource", "module-fit", "module-selection", "tracker-geometry",
                                                 "inverter-selection"])
        self.assertEqual(pipeline.reused, ["design-basis"])

    def test_a_change_late_in_the_chain_leaves_the_earlier_studies_alone(self):
        run(self.target)
        edit_json(home(self.target) / "inputs" / "tracker-geometry.json", lambda d: d.update(max_rotation_deg=50))
        pipeline, _ = run(self.target)
        self.assertEqual(pipeline.reused, ["solar-resource", "design-basis", "module-fit", "module-selection"])
        self.assertEqual(pipeline.recalculated, ["tracker-geometry", "inverter-selection"])

    def test_the_stored_result_is_the_same_as_a_new_calculation(self):
        run(self.target)
        stored, _ = run(self.target)
        again, _ = run(self.target, force=True)
        self.assertEqual(again.recalculated, list(TRACKER))
        for module_id in TRACKER:
            old = read_json(stored.build / module_id / "outputs.json")
            self.assertEqual(old["outputs"], read_json(again.build / module_id / "outputs.json")["outputs"])

    def test_the_language_is_part_of_what_a_result_depends_on(self):
        run(self.target)
        pipeline, _ = run(self.target, language="en")
        self.assertEqual(pipeline.recalculated, list(TRACKER))

    def test_a_failed_calculation_leaves_no_stale_fingerprint(self):
        run(self.target)
        edit_json(home(self.target) / "inputs" / "tracker-geometry.json", lambda d: d.update(gcr=2.0))
        with self.assertRaises(Exception):
            run(self.target)
        edit_json(home(self.target) / "inputs" / "tracker-geometry.json", lambda d: d.update(gcr=0.35))
        pipeline, _ = run(self.target)
        self.assertIn("tracker-geometry", pipeline.recalculated)

    def test_reused_modules_keep_their_open_matters_in_the_status(self):
        first, _ = run(self.target)
        blockers = read_json(first.build / "status.json")["blockers"]
        second, _ = run(self.target)
        self.assertEqual(read_json(second.build / "status.json")["blockers"], blockers)

    def test_a_project_without_an_installation_block_runs(self):
        edit_json(home(self.target) / "project.json", lambda d: d.pop("installation", None))
        pipeline, _ = run(self.target)
        self.assertEqual(pipeline.recalculated, list(TRACKER))

    def test_an_asset_removed_from_the_build_is_gone_from_build_and_published_folder(self):
        run(self.target)
        build = Project.load(self.target).build_path / "solar-resource"
        old = build / "assets" / "old-figure.png"
        old.write_bytes(b"x")
        edit_json(home(self.target) / "inputs" / "solar-resource.json", lambda d: d["array"].update(albedo=0.31))
        run(self.target)
        self.assertFalse(old.exists())

    def test_a_published_asset_that_is_no_longer_built_is_removed_but_user_files_stay(self):
        from pvharness.core import publishing
        project = Project.load(self.target)
        build = Path(self.folder.name) / "build"
        (build / "assets").mkdir(parents=True)
        (build / "assets" / "a.png").write_bytes(b"a")
        (build / "assets" / "b.png").write_bytes(b"b")
        project.publish["m"] = {"assets": "out"}
        publishing.publish(project, "m", build, build / "t.md")
        user = self.target / "out" / "mine.txt"
        user.write_text("keep")
        (build / "assets" / "a.png").unlink()
        publishing.publish(project, "m", build, build / "t.md")
        self.assertFalse((self.target / "out" / "a.png").exists())
        self.assertTrue((self.target / "out" / "b.png").exists())
        self.assertTrue(user.exists())

    def test_the_digest_of_a_directory_ignores_pycache_and_sees_other_files(self):
        from pvharness.core import fingerprint
        folder = Path(self.folder.name) / "plugin"
        folder.mkdir()
        (folder / "a.py").write_text("x")
        before = fingerprint.directory_digest(folder)
        (folder / "__pycache__").mkdir()
        (folder / "__pycache__" / "a.pyc").write_bytes(b"1")
        self.assertEqual(fingerprint.directory_digest(folder), before)
        (folder / "a.py").write_text("y")
        self.assertNotEqual(fingerprint.directory_digest(folder), before)


if __name__ == "__main__":
    unittest.main()
