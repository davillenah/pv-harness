"""Findings of the second audit: the document modules tolerate what an installation does not publish."""
import json
import shutil
import tempfile
import unittest
from pathlib import Path

from pvharness.core.project import home
from pvharness.core.errors import ParameterError
from pvharness.core.pipeline import Pipeline
from pvharness.core.project import Project
from pvharness.core.registry import Registry
from tests.integration.test_examples import EXAMPLES, SyntheticTransport
from tests.support import ReplayTransport, copy_project, edit_inputs, edit_json, raw_inputs, raw_part


class ReferenceVariantTest(unittest.TestCase):
    """The reference project run again after an edit of its inputs."""

    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.directory = copy_project(Path(directory.name))

    def edit(self, module, change):
        edit_inputs(home(self.directory), module, change)

    def run_project(self, language="es"):
        project = Project.load(self.directory)
        pipeline = Pipeline(project, Registry.discover(*project.plugin_directories), draw_figures=False,
                            transport=ReplayTransport(), report_language=language)
        self.reports = {r.module_id: r for r in pipeline.run()}
        self.skipped = pipeline.skipped
        return pipeline

    def report(self, module, language="es"):
        build = self.directory / ".pvharness" / "build"
        return (build if language == "es" else build / language).joinpath(module, "report.md").read_text("utf-8")


class EarthingTest(ReferenceVariantTest):
    def test_a_tn_system_has_no_electrode_resistance_limit_and_the_documents_are_still_produced(self):
        self.edit("earthing-protection", lambda d: d.update(earthing_system="TN-S"))
        self.edit("technical-specification", lambda d: d["owner_requirements"].update(max_earth_resistance_ohm=None))
        self.run_project()
        for module in ("regulatory-compliance", "consolidated-report", "technical-specification"):
            self.assertIn(module, self.reports, module)
            self.assertNotIn("@@", self.report(module))
        names = {o.name for o in self.reports["technical-specification"].envelope.outputs}
        self.assertNotIn("specification.earth_limit", names)
        self.assertIn("Zs", self.report("technical-specification"))

    def test_an_owner_requirement_still_applies_under_tn(self):
        self.edit("earthing-protection", lambda d: d.update(earthing_system="TN-S"))
        self.run_project()
        outputs = {o.name: o.value for o in self.reports["technical-specification"].envelope.outputs}
        self.assertEqual(outputs["specification.earth_limit"], 10)


class ConnectedModulesTest(ReferenceVariantTest):
    """When the inverters leave modules disconnected the generator is what is connected."""

    def record(self, module):
        path = self.directory / ".pvharness" / "build" / module / "results.json"
        return json.loads(path.read_text("utf-8"))

    def values(self, module):
        return {o.name: o.value for o in self.reports[module].envelope.outputs}

    def test_the_generator_is_what_is_connected_and_the_documents_state_both_capacities(self):
        self.edit("inverter-selection",
                  lambda d: d.update(configurations=[c for c in d["configurations"] if c["removed_modules"] == 4]))
        self.run_project()
        supplied = self.values("array-layout")["layout.module_count"]
        inverter = self.values("electrical-design")
        self.assertEqual(inverter["inverter.modules"], supplied - 4)
        self.assertAlmostEqual(inverter["inverter.dc_power"], self.values("array-layout")["layout.dc_power"] * (supplied - 4) / supplied)
        facts = self.record("consolidated-report")["facts"]
        self.assertEqual((facts["modules"], facts["modules_supplied"]), (supplied - 4, supplied))
        self.assertIn(str(supplied), self.values("consolidated-report")["report.pending_items"][-1])
        self.assertAlmostEqual(self.record("energy-yield")["production"]["dc_kwp"], inverter["inverter.dc_power"])


class WithoutWindTest(ReferenceVariantTest):
    """The document modules still run when the project has no wind action study."""

    def test_the_documents_are_produced_and_say_the_wind_was_not_studied(self):
        edit_json(home(self.directory) / "project.json", lambda d: d.update(modules=[m for m in d["modules"] if m != "wind-action"]))
        self.run_project()
        for module in ("regulatory-compliance", "consolidated-report", "technical-specification"):
            self.assertIn(module, self.reports, module)
            self.assertNotIn("@@", self.report(module))
        pending = {o.name: o.value for o in self.reports["consolidated-report"].envelope.outputs}["report.pending_items"]
        self.assertTrue(any("viento" in item for item in pending))
        self.assertIn("no_wind", {o.name: o.value for o in self.reports["technical-specification"].envelope.outputs}
                      ["specification.open_conditions"])
        self.assertTrue(any("viento" in b for b in self.reports["regulatory-compliance"].blockers))

    def test_the_report_quotes_dashes_without_shading_study(self):
        from pvharness.modules.consolidated_report import facts
        self.run_project()
        values = {o.name: o.value for r in self.reports.values() for o in r.envelope.outputs}
        text = json.loads((home(self.directory) / "inputs" / "consolidated-report.json").read_text("utf-8"))["output_text"]
        for name in ("shading.incidence_loss", "shading.obstacle_loss_min", "shading.obstacle_loss_max"):
            values.pop(name, None)
        self.assertEqual(facts.build(values, text)["iam"], "–")


class WithoutLoadTest(ReferenceVariantTest):
    """The production does not need a load: self-use and coverage exist only when there is one."""

    def setUp(self):
        super().setUp()
        self.run_project()
        self.values = {o.name: o.value for r in self.reports.values() for o in r.envelope.outputs}

    def sizing(self, values):
        from pvharness.modules.energy_yield.production import parameters
        from pvharness.modules.energy_yield.production.module import SizingProductionModule
        module, p = SizingProductionModule(), parameters.parse(raw_part("production", "energy-yield"))
        results = module.compute(p, values)
        return module, p, results

    def test_production_is_calculated_without_a_load_and_leaves_no_self_use(self):
        values = {k: v for k, v in self.values.items() if k != "load.profile"}
        module, p, results = self.sizing(values)
        names = {o.name for o in module.outputs(p, results)}
        self.assertIn("production.annual", names)
        self.assertNotIn("production.self_use", names)
        markers = module.markers(p, results)
        self.assertNotIn("@@", "".join(markers.values()))
        self.assertIn("principal", markers["LOAD_COMMENT"])
        self.assertIn("no se calcula", markers["TABLE_COVERAGE"])
        with tempfile.TemporaryDirectory() as temp:  # the templates link both figures: they exist, with the reason
            drawn = {Path(f).name for f in module.figures(p, results, Path(temp))}
        self.assertTrue({"load_coverage.png", "self_use.png"} <= drawn)

    def test_with_a_load_the_self_use_is_published(self):
        module, p, results = self.sizing(self.values)
        self.assertIn("production.self_use", {o.name for o in module.outputs(p, results)})
        self.assertNotIn("no se calcula", module.markers(p, results)["TABLE_COVERAGE"])

    def test_the_report_quotes_a_dash_without_self_use_and_refuses_an_unknown_window(self):
        from pvharness.modules.consolidated_report import facts
        text = json.loads((home(self.directory) / "inputs" / "consolidated-report.json").read_text("utf-8"))["output_text"]
        values = {k: v for k, v in self.values.items() if k != "production.self_use"}
        self.assertEqual(facts.build(values, text)["self_use"], "–")
        text = dict(text, self_use_window="99")
        with self.assertRaisesRegex(ParameterError, r"self_use_window.*'99'.*production.self_use"):
            facts.build(self.values, text)


class RowShadingOwnerTest(unittest.TestCase):
    def test_the_layout_does_not_read_the_irradiation_for_the_row_shade(self):
        manifest = Registry.discover().get("array-layout")
        self.assertNotIn("solar.monthly", manifest.optional + manifest.requires)


class ManifestHonestyTest(unittest.TestCase):
    def test_dc_design_reads_the_areas_of_the_user_so_it_is_not_reference_structure_only(self):
        from pvharness.core import installation
        manifest = Registry.discover().get("electrical-design")
        self.assertFalse(manifest.reference_structure_only)
        self.assertIsNone(installation.areas_matter(manifest, {installation.LAYOUT_FRAME: {"user_defined": True}}, "en"))

    def test_a_requirement_is_read_by_the_code_of_its_module(self):
        registry = Registry.discover()
        for module_id, name in (("wind-action", "layout.dc_power"), ("battery-circuit", "storage.battery")):
            manifest = registry.get(module_id)
            self.assertNotIn(name, manifest.requires, module_id)
            source = "".join(p.read_text("utf-8") for p in manifest.directory.glob("*.py"))
            self.assertNotIn(f'"{name}"', source, module_id)
        dc = registry.get("electrical-design").directory / "dc"  # the DC part counts the modules of its strings
        self.assertNotIn('"layout.module_count"', "".join(p.read_text("utf-8") for p in dc.glob("*.py")))


class TrackerProjectTest(unittest.TestCase):
    def test_modules_without_a_method_for_trackers_are_skipped_with_a_reason_not_refused(self):
        with tempfile.TemporaryDirectory() as temp:
            target = Path(temp) / "project"
            shutil.copytree(EXAMPLES / "ground-tracker", target, ignore=shutil.ignore_patterns("build", "cache"))
            edit_json(home(target) / "project.json", lambda d: d["modules"].extend(
                ["electrical-design", "energy-yield", "economic-evaluation",
                 "wind-action", "regulatory-compliance", "consolidated-report", "equipment-lists",
                 "technical-specification"]))
            pipeline = Pipeline(Project.load(target), Registry.discover(), draw_figures=False,
                                transport=SyntheticTransport())
            ran = [r.module_id for r in pipeline.run()]
        self.assertEqual(ran, ["solar-resource", "design-basis", "module-fit", "module-selection", "tracker-geometry"])
        self.assertIn("tracker", pipeline.skipped["electrical-design"])
        self.assertIn("electrical-design", pipeline.skipped["energy-yield"])
        self.assertEqual(len(pipeline.skipped), 8)

    def test_the_tracker_states_the_layout_values_it_can_state(self):
        with tempfile.TemporaryDirectory() as temp:
            target = Path(temp) / "project"
            shutil.copytree(EXAMPLES / "ground-tracker", target, ignore=shutil.ignore_patterns("build", "cache"))
            pipeline = Pipeline(Project.load(target), Registry.discover(), draw_figures=False,
                                transport=SyntheticTransport())
            reports = {r.module_id: r for r in pipeline.run()}
        values = {o.name: o.value for o in reports["tracker-geometry"].envelope.outputs}
        self.assertEqual(values["layout.pitch"], values["tracker.pitch"])
        self.assertIn(values["layout.configuration"], ("Portrait", "Landscape"))
        self.assertFalse(values["layout.frame"]["user_defined"])
        self.assertNotIn("layout.placements", values)


if __name__ == "__main__":
    unittest.main()
