"""Invented example projects, one per kind of installation: what the harness can do for each is stated here."""
import shutil
import tempfile
import unittest
from pathlib import Path

from pvharness.core.project import home
from pvharness.core.errors import ParameterError
from pvharness.core.pipeline import Pipeline
from pvharness.core.project import Project
from pvharness.core.registry import Registry
from pvharness.core.simulation import simulate
from pvharness.core.storage import read_json
from tests.support import edit_inputs, edit_json

EXAMPLES = Path(__file__).resolve().parents[2] / "examples"
BASE = {"solar-resource", "design-basis", "module-fit", "module-selection", "array-layout"}
SITE = "site-loads-foundations"
DESIGN = {"electrical-design", "energy-yield", "economic-evaluation"}
EXPECTED = {  # example: (modules calculated, modules without a method)
    "residential-pitched-roof": (BASE | DESIGN | {SITE, "surface-planes"}, set()),
    "commercial-flat-roof": (BASE | DESIGN | {SITE}, set()),
    "ground-mounted": (BASE | DESIGN | {SITE, "ground-wind", "equipment-lists", "technical-specification", "commissioning", "operation-maintenance", "grid-connection", "capacity-test", "storage-dispatch", "lender-model", "handover-register", "inspection-test-plan", "decommissioning-plan", "carbon-footprint", "glare-study"}, set()),
    "carport": (BASE, {"shading"}),
    "existing-structure": (BASE | {"shading", "structural-handover"}, set()),
    "ground-tracker": ({"solar-resource", "design-basis", "module-fit", "module-selection", "tracker-geometry"}, set()),
    "rural-off-grid-roof": (BASE | {"energy-storage", "battery-circuit"}, set()),
}


class SyntheticTransport:
    """Invented radiation series answering in place of the external service."""

    def __init__(self):
        self.data = read_json(EXAMPLES / "synthetic-radiation.json")

    def get_json(self, url):
        return self.data["horizontal" if "angle=0&" in url else "plane"]


def run(name, language, directory):
    target = Path(directory) / name
    shutil.copytree(EXAMPLES / name, target, ignore=shutil.ignore_patterns("build", "cache", "simulaciones", "simulations"))
    pipeline = Pipeline(Project.load(target), Registry.discover(), draw_figures=False,
                        transport=SyntheticTransport(), report_language=language)
    return pipeline, pipeline.run()


class ExampleSimulationTest(unittest.TestCase):
    def test_a_simulation_states_what_was_not_calculated(self):
        with tempfile.TemporaryDirectory() as temp:
            target = Path(temp) / "project"
            shutil.copytree(EXAMPLES / "carport", target)
            done = simulate(Project.load(target), Registry.discover(), draw_figures=False,
                            transport=SyntheticTransport(), root=Path(temp) / "simulations")
            summary = (done.directory / "es" / "LEEME.md").read_text(encoding="utf-8")
            self.assertIn("No hay método", summary)
            folders = sorted(p.name for p in (done.directory / "es").glob("0*"))
            # the solar and structural memos are written; without an electrical memo the module fit and selection
            # are delivered on their own; the layout is part of FV-MC-01
            self.assertEqual(folders, ["01_Recurso_Solar", "02_Ajuste_Fisico_de_Modulos",
                                       "02_Seleccion_de_Modulos", "04_Calculo_Estructural"])
            self.assertIn("mounting carport", (done.directory / ".pvharness" / "council" / "brief.md")
                          .read_text(encoding="utf-8"))


class SurfacesAndRowsTest(unittest.TestCase):
    def test_rows_on_the_ground_stand_apart(self):
        with tempfile.TemporaryDirectory() as temp:
            _, reports = run("ground-mounted", "es", temp)
            values = {k: v for r in reports for k, v in r.envelope.values().items()}
            rows = sorted({p["across_m"] for p in values["layout.placements"]})
            depth = values["layout.placements"][0]["size_across_m"]
            self.assertGreater(len(rows), 1)
            self.assertGreater(rows[1] - rows[0], depth * 1.3)

    def test_the_shade_between_rows_is_stated_by_its_own_study_only(self):
        with tempfile.TemporaryDirectory() as temp:
            _, reports = run("ground-mounted", "en", temp)
            found = {r.module_id: r for r in reports}
            self.assertFalse([b for b in found["array-layout"].blockers if "annual in-plane irradiation" in b])
            self.assertTrue([b for b in found["energy-yield"].blockers if "between rows" in b])

    def test_each_surface_keeps_its_plane_and_stays_open(self):
        with tempfile.TemporaryDirectory() as temp:
            _, reports = run("residential-pitched-roof", "en", temp)
            layout = next(r for r in reports if r.module_id == "array-layout")
            areas = layout.envelope.values()["layout.areas"]
            self.assertEqual(areas[1]["azimuth_deg"], 270.0)
            self.assertNotIn("azimuth_deg", areas[0])
            self.assertTrue(any("Roof slope 2" in b for b in layout.blockers))


class LayoutNotesTest(unittest.TestCase):
    def report(self, name, language):
        with tempfile.TemporaryDirectory() as temp:
            pipeline, _ = run(name, language, temp)
            return (pipeline.build / "array-layout" / "report.md").read_text(encoding="utf-8")

    def test_the_report_states_how_rows_are_spaced(self):
        self.assertIn("Spaced rows:", self.report("ground-mounted", "en"))
        self.assertIn("Filas separadas:", self.report("ground-mounted", "es"))

    def test_the_report_states_the_plane_of_each_surface(self):
        self.assertIn("azimuth 270", self.report("residential-pitched-roof", "en"))


class ProductionTest(unittest.TestCase):
    def test_a_pitched_roof_reaches_production_and_states_the_obstacles(self):
        with tempfile.TemporaryDirectory() as temp:
            _, reports = run("residential-pitched-roof", "en", temp)
            by_id = {r.module_id: r for r in reports}
            self.assertGreater(by_id["energy-yield"].envelope.values()["production.annual"], 0)
            self.assertTrue(any("obstacles" in b for b in by_id["energy-yield"].blockers))
            fixed = [k for k, _ in by_id["energy-yield"].envelope.values()["production.losses"]["fixed"]]
            self.assertNotIn("obstacles", fixed)


class ConnectionTest(unittest.TestCase):
    def test_an_exporting_project_is_not_warned_about_zero_export(self):
        with tempfile.TemporaryDirectory() as temp:
            _, reports = run("residential-pitched-roof", "en", temp)
            inverter = next(r for r in reports if r.module_id == "electrical-design")
            self.assertFalse(any("zero export" in w for w in inverter.warnings))


class GenericWordingTest(unittest.TestCase):
    def report(self, language):
        with tempfile.TemporaryDirectory() as temp:
            pipeline, reports = run("residential-pitched-roof", language, temp)
            ac = next(r for r in reports if r.module_id == "electrical-design")
            return (pipeline.build / "electrical-design" / "report.md").read_text(encoding="utf-8"), ac.blockers

    def test_an_exporting_project_gets_export_wording(self):
        text, _ = self.report("es")
        self.assertIn("Entrega de excedentes", text)
        self.assertNotIn("inyección cero", text.split("# Referencias")[0].split("## Entrega de excedentes")[0])
        self.assertNotIn("AEA", text)

    def test_the_inverter_report_does_not_ask_for_zero_export(self):
        with tempfile.TemporaryDirectory() as temp:
            pipeline, _ = run("residential-pitched-roof", "en", temp)
            text = (pipeline.build / "electrical-design" / "report.md").read_text(encoding="utf-8")
        self.assertIn("## Export of the surplus", text)
        self.assertNotIn("zero export", text.lower())

    def test_a_country_without_wording_is_stated(self):
        with tempfile.TemporaryDirectory() as temp:
            target = Path(temp) / "project"
            shutil.copytree(EXAMPLES / "residential-pitched-roof", target, ignore=shutil.ignore_patterns("build", "cache"))
            edit_json(home(target) / "project.json", lambda d: d["installation"].update(country="ZZ"))
            pipeline = Pipeline(Project.load(target), Registry.discover(), draw_figures=False,
                                transport=SyntheticTransport(), report_language="en")
            ac = next(r for r in pipeline.run() if r.module_id == "electrical-design")
            text = (pipeline.build / "electrical-design" / "report.md").read_text(encoding="utf-8")
        self.assertIn("IEC 60364-7-712", text)
        self.assertTrue(any("generic" in b for b in ac.blockers))

    def test_the_placeholder_country_of_the_examples_raises_no_such_matter(self):
        _, blockers = self.report("en")  # the inverter part has open matters of its own that say "generic text"
        self.assertFalse(any("generic one is used" in b for b in blockers))


class PlanesInDcTest(unittest.TestCase):
    def test_surfaces_with_another_plane_keep_the_dc_design_open(self):
        with tempfile.TemporaryDirectory() as temp:
            _, reports = run("residential-pitched-roof", "en", temp)
            dc = next(r for r in reports if r.module_id == "electrical-design")
            self.assertTrue(any("assigned by plane" in m for m in dc.blockers))


class VariabilityTest(unittest.TestCase):
    def test_p90_stays_open_without_a_source_of_variability(self):
        with tempfile.TemporaryDirectory() as temp:
            _, reports = run("ground-mounted", "en", temp)
            sizing = next(r for r in reports if r.module_id == "energy-yield")
            self.assertTrue(any("P90" in b for b in sizing.blockers))


class SinglePhaseTest(unittest.TestCase):
    def test_the_residential_feeder_is_single_phase(self):
        with tempfile.TemporaryDirectory() as temp:
            _, reports = run("residential-pitched-roof", "es", temp)
            ac = next(r for r in reports if r.module_id == "electrical-design")
            self.assertEqual(ac.envelope.values()["ac.feeder"]["voltage_v"], 230)
            self.assertFalse(any("fases" in b for b in ac.blockers))
            report = (Path(temp) / "residential-pitched-roof" / ".pvharness" / "build" / "electrical-design" / "report.md")
            text = report.read_text(encoding="utf-8")
            self.assertIn("Caída de tensión monofásica", text)
            self.assertNotIn("tetrapolar", text)

    def test_an_inverter_of_other_phases_is_refused(self):
        with tempfile.TemporaryDirectory() as temp:
            target = Path(temp) / "project"
            shutil.copytree(EXAMPLES / "residential-pitched-roof", target)
            edit_inputs(home(target), "inverter-selection", lambda d: d["inverters"][0].update(phases=3))
            with self.assertRaisesRegex(ParameterError, "phases differ"):
                Pipeline(Project.load(target), Registry.discover(), draw_figures=False,
                         transport=SyntheticTransport()).run()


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
                    stated = [item for items in status["blockers"].values() for item in items]
                    self.assertTrue(all(pipeline.skipped[m] in stated for m in without))  # under its memo
                    for module_id in calculated:
                        self.assertNotIn("@@", (pipeline.build / module_id / "report.md").read_text(encoding="utf-8"))


MEMOS = {  # example: the memos issued
    "residential-pitched-roof": {"memo-01-solar", "memo-02-electrical", "memo-03-yield", "memo-04-structural"},
    "commercial-flat-roof": {"memo-01-solar", "memo-02-electrical", "memo-03-yield", "memo-04-structural"},
    "ground-mounted": {"memo-01-solar", "memo-02-electrical", "memo-03-yield", "memo-04-structural"},
    "carport": {"memo-01-solar", "memo-04-structural"},
    "existing-structure": {"memo-01-solar"},  # the data sheet FV-HD-01 replaces FV-MC-04
    "ground-tracker": {"memo-01-solar", "memo-04-structural"},
    "rural-off-grid-roof": {"memo-01-solar", "memo-04-structural"},
}


class ExampleMemosTest(unittest.TestCase):
    def test_every_issued_memo_is_complete_in_both_languages(self):
        for name, expected in MEMOS.items():
            for language in ("es", "en"):
                with self.subTest(example=name, language=language), tempfile.TemporaryDirectory() as temp:
                    pipeline, reports = run(name, language, temp)
                    self.assertEqual({d.id for d in pipeline.issued(reports)}, expected)
                    status = read_json(pipeline.build / "status.json")
                    if "memo-04-structural" in expected:
                        self.assertIn("memo-04-structural", status["blockers"])  # its checks are still open
                    for memo in expected:
                        text = (pipeline.build / memo / "report.md").read_text(encoding="utf-8")
                        self.assertNotIn("@@", text)
                        self.assertNotIn("FV-MC" if language == "en" else "PV-CR", text)


if __name__ == "__main__":
    unittest.main()
