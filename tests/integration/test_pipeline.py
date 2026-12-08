import contextlib
import io
import json
import tempfile
import textwrap
import unittest
from dataclasses import replace
from pathlib import Path

from pvharness.core.project import home
from pvharness.cli import main
from pvharness.contracts.envelope import Envelope, Output, load_envelope
from pvharness.core.pipeline import Pipeline
from pvharness.core.project import Project
from pvharness.core.registry import Registry
from pvharness.core.services import OfflineTransport
from pvharness.core.storage import read_json, write_json
from tests.support import (MODULES, REFERENCE_PROJECT, ReplayTransport, copy_project, edit_json,
                           require_reference_project)

PLUGIN = '''
from pvharness.contracts.envelope import Output
from pvharness.core.module import Module


class AreaModule(Module):
    def parse(self, raw):
        return raw

    def compute(self, parameters, requirements):
        return requirements["external.length"] * parameters["width"]

    def outputs(self, parameters, results):
        return [Output("addon.area", results, "m2")]

    def markers(self, parameters, results):
        return {"AREA": str(results)}

    def serialize(self, parameters, results):
        return {"area": results}
'''


class PipelineTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.temp = Path(directory.name)
        self.directory = copy_project(self.temp)

    def run_project(self, draw_figures=False):
        project = Project.load(self.directory)
        self.transport = ReplayTransport()
        return Pipeline(project, Registry.discover(*project.plugin_directories), draw_figures=draw_figures,
                        transport=self.transport).run()

    def test_runs_in_dependency_order_and_publishes_a_valid_exchange(self):
        reports = self.run_project()
        self.assertEqual([r.module_id for r in reports], list(MODULES))
        exchange = json.loads((self.directory / ".pvharness" / "build" / "exchange.json").read_text(encoding="utf-8"))
        for data in exchange["modules"]:
            load_envelope(data)

    def test_templates_are_never_modified(self):
        registry = Registry.discover()
        before = {i: registry.get(i).template.read_bytes() for i in registry.ids()}
        self.run_project()
        self.assertEqual(before, {i: registry.get(i).template.read_bytes() for i in registry.ids()})

    def test_reports_have_no_leftover_markers(self):
        self.run_project()
        for report in (self.directory / ".pvharness" / "build").glob("*/report.md"):
            self.assertNotIn("@@", report.read_text(encoding="utf-8"))

    def test_english_run_draws_figures_and_leaves_templates_and_spanish_build_alone(self):
        project = Project.load(self.directory)
        registry = Registry.discover()
        before = {i: registry.get(i).template_for("en").read_bytes() for i in MODULES}
        Pipeline(project, registry, transport=ReplayTransport(), report_language="en").run()
        build = self.directory / ".pvharness" / "build"
        self.assertEqual(before, {i: registry.get(i).template_for("en").read_bytes() for i in MODULES})
        for module in MODULES:
            self.assertNotIn("@@", (build / "en" / module / "report.md").read_text(encoding="utf-8"))
        for relative in ("array-layout/assets/layout_sequence.png", "wind-action/assets/wind_sequence.png",
                         "shading/assets/shading_sequence.png"):
            self.assertGreater((build / "en" / relative).stat().st_size, 0, relative)
        self.assertFalse((build / "solar-resource").exists())

    def test_change_in_one_module_is_reported_downstream(self):
        self.run_project()
        edit_json(home(self.directory) / "inputs" / "solar-resource.json", lambda d: d["array"].update(tilt=25.0))
        changed = {r.module_id: r.changed for r in self.run_project()}
        self.assertIn("array.tilt", changed["solar-resource"])
        self.assertIn("layout.overhang_per_side", changed["array-layout"])
        self.assertTrue([u for u in self.transport.requests if "angle=25.0" in u], "PVGIS must be asked for the new plane")

    def test_figures_and_static_assets_are_written(self):
        self.run_project(draw_figures=True)
        for relative in ("solar-resource/assets/monthly_irradiation.png", "solar-resource/assets/azimuth_plane.png",
                         "solar-resource/assets/solar_sequence.png",
                         "module-selection/assets/mounting_configurations.png"):
            self.assertGreater((self.directory / ".pvharness" / "build" / relative).stat().st_size, 0, relative)

    def test_addon_consumes_data_from_another_discipline(self):
        addon = self.temp / "addons" / "area_addon_plugin"
        addon.mkdir(parents=True)
        (addon / "__init__.py").write_text("", encoding="utf-8")
        (addon / "module.py").write_text(textwrap.dedent(PLUGIN), encoding="utf-8")
        (addon / "template.es.md").write_text("Area: @@AREA@@", encoding="utf-8")
        write_json(addon / "manifest.json", {
            "id": "area-addon", "version": "1.0.0", "title": "Area", "template": "template.es.md",
            "entry_point": "area_addon_plugin.module:AreaModule",
            "requires": ["external.length"], "publishes": ["addon.area"]})
        other = Envelope.create("fire-protection", "p", "survey", "1.0.0", [Output("external.length", 10, "m")])
        write_json(self.directory / "other.json", other.to_dict())
        write_json(home(self.directory) / "inputs" / "area-addon.json", {"width": 2})
        edit_json(home(self.directory) / "project.json", lambda d: d.update(
            modules=["area-addon"], imports=["other.json"], plugin_directories=["../addons"]))
        report = self.run_project()[0]
        self.assertEqual(report.envelope.values(), {"addon.area": 20})


class CliTest(unittest.TestCase):
    def call(self, *arguments):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = main(list(arguments))
        return code, out.getvalue(), err.getvalue()

    def test_lists_modules(self):
        code, out, _ = self.call("modules")
        self.assertEqual(code, 0)
        self.assertIn("solar-resource", out)

    def test_run_and_validate(self):
        with tempfile.TemporaryDirectory() as directory:
            project = copy_project(directory)
            self.assertEqual(self.call("run", str(project), "--no-figures", "--offline")[0], 0)
            code, out, _ = self.call("validate", str(project / ".pvharness" / "build" / "exchange.json"))
            self.assertEqual((code, "valid" in out), (0, True))

    def test_expected_failures_return_an_error_code(self):
        code, _, err = self.call("run", "missing-project")
        self.assertEqual(code, 1)
        self.assertIn("error:", err)

    def test_knowledge_search(self):
        code, out, _ = self.call("knowledge", "search", "IEC 61215")
        self.assertEqual(code, 0)
        self.assertIn("R-001", out)


class StatusTest(unittest.TestCase):
    def test_open_matters_keep_the_documents_in_draft_and_optional_studies_can_be_left_out(self):
        require_reference_project()
        with tempfile.TemporaryDirectory() as directory:
            project = Project.load(REFERENCE_PROJECT)
            reduced = replace(project, modules=tuple(m for m in project.modules if m != "economic-evaluation"))
            Pipeline(reduced, Registry.discover(), build_directory=Path(directory), draw_figures=False,
                     transport=OfflineTransport()).run()
            status = read_json(Path(directory) / "status.json")
            self.assertEqual(status["state"], "draft")
            self.assertIn("technical-specification", status["blockers"])



if __name__ == "__main__":
    unittest.main()
