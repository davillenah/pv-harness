import dataclasses
import os
import tempfile
import unittest
from pathlib import Path

from pvharness.core.council import ACCEPTED, Council
from pvharness.core.simulation import refresh
from pvharness.core.errors import DependencyError
from pvharness.core.hidden import INTERNAL
from pvharness.core.project import Project
from pvharness.core.registry import Registry
from pvharness.core.services import OfflineTransport
from pvharness.core.simulation import SIMULATIONS_VARIABLE, _figures, existing, simulate
from pvharness.core.storage import read_json, write_json
from tests.support import ROOT, copy_project, require_reference_project

OFF_GRID = ("solar-resource", "design-basis", "module-fit", "module-selection", "array-layout", "wind-action", "shading", "energy-storage")


class SimulationTest(unittest.TestCase):
    def setUp(self):
        require_reference_project()
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.directory = copy_project(Path(directory.name))
        self.root = Path(directory.name) / "simulations"
        saved = os.environ.get(SIMULATIONS_VARIABLE)
        os.environ[SIMULATIONS_VARIABLE] = str(self.root)
        self.addCleanup(lambda: os.environ.pop(SIMULATIONS_VARIABLE, None) if saved is None
                        else os.environ.__setitem__(SIMULATIONS_VARIABLE, saved))

    def simulate(self, **changes):
        project = dataclasses.replace(Project.load(self.directory), **changes)
        return simulate(project, Registry.discover(), draw_figures=False, transport=OfflineTransport())

    def test_simulations_are_numbered_and_show_only_what_the_user_receives(self):
        first, second = self.simulate(), self.simulate()
        self.assertEqual((first.directory.name, second.directory.name), ("sim-001", "sim-002"))
        visible = sorted(p.name for p in second.directory.iterdir() if not p.name.startswith("."))
        self.assertEqual(visible[:2], ["00_Bases_de_Diseno", "01_Recurso_Solar"])
        self.assertIn("14_Pliego_de_Especificaciones_Tecnicas", visible)
        self.assertEqual(visible[-1], "LEEME.md")
        for path in second.directory.rglob("*"):
            if INTERNAL not in path.parts:
                self.assertNotEqual(path.suffix, ".json", path)
        self.assertTrue((second.directory / INTERNAL / "build" / "exchange.json").is_file())
        if os.name == "nt":
            self.assertTrue((second.directory / INTERNAL).stat().st_file_attributes & 2)
        self.assertNotIn("Primera simulación", (second.directory / "LEEME.md").read_text(encoding="utf-8"))
        self.assertEqual((second.directory.parent / ".gitignore").read_text(encoding="utf-8").strip(), "*")

    def test_the_council_is_a_stage_of_every_simulation(self):
        first = self.simulate()
        self.assertEqual(first.status["state"], "draft")
        self.assertIn("council", first.status["blockers"])
        self.assertTrue((first.directory / INTERNAL / "council" / "brief.md").is_file())
        self.assertIn("Consejo de soluciones", (first.directory / "LEEME.md").read_text(encoding="utf-8"))
        council = Council(self.directory)
        system = Project.load(self.directory).system_type
        council.propose(system, 1, "keep the design\n\n## New demands\n- verify the anchorage", "2026-01-01")
        council.decide(system, 1, ACCEPTED)
        self.assertIn("no redactó el problema", (first.directory / "LEEME.md").read_text(encoding="utf-8"))
        updated = refresh(Project.load(self.directory), Registry.discover(), 1)
        self.assertNotIn("council", updated["blockers"])
        self.assertTrue((first.directory / INTERNAL / "council" / "proposal.md").is_file())
        summary = (first.directory / "LEEME.md").read_text(encoding="utf-8")
        self.assertNotIn("Consejo de soluciones", summary)
        self.assertIn("Propuesta aceptada.", summary)
        self.assertIn("keep the design", summary)
        second = self.simulate()
        self.assertIn("council", second.status["blockers"])
        self.assertIn("verify the anchorage",
                      (second.directory / INTERNAL / "council" / "brief.md").read_text(encoding="utf-8"))

    def test_a_failed_run_leaves_no_folder(self):
        (self.directory / "inputs" / "wind-action.json").unlink()
        with self.assertRaises(Exception):
            self.simulate()
        self.assertEqual(existing(self.root), [])

    def test_an_off_grid_project_runs_its_own_chain(self):
        write_json(self.directory / "inputs" / "energy-storage.json",
                   read_json(ROOT / "src" / "pvharness" / "modules" / "energy_storage" / "example.es.json"))
        done = self.simulate(modules=OFF_GRID, system_type="off-grid")
        self.assertTrue((done.directory / "15_Almacenamiento_y_Autonomia").is_dir())
        self.assertEqual(done.status["state"], "draft")
        self.assertIn("off-grid", (done.directory / "LEEME.md").read_text(encoding="utf-8"))

    def test_grid_studies_are_refused_off_grid(self):
        with self.assertRaisesRegex(DependencyError, "ac-design"):
            self.simulate(system_type="off-grid")


class FiguresTest(unittest.TestCase):
    def test_progress_follows_the_numbers_of_each_area(self):
        exchange = {"modules": [{"outputs": [
            {"name": "layout.module_count", "value": 16},
            {"name": "layout.areas", "value": [{"id": "S1", "name": "Roof", "modules": 12, "kwp": 5.4},
                                               {"id": "S2", "name": "Roof 2", "modules": 4, "kwp": 1.8}]},
            {"name": "dc.strings", "value": [{"string": "S1", "circuit_length_m": 22.3}]},
            {"name": "flag", "value": True}]}]}
        self.assertEqual(_figures(exchange), {"layout.module_count": 16, "layout.areas.S1.modules": 12,
                                              "layout.areas.S1.kwp": 5.4, "layout.areas.S2.modules": 4,
                                              "layout.areas.S2.kwp": 1.8})


if __name__ == "__main__":
    unittest.main()


class GlobalNumberingTest(unittest.TestCase):
    def test_every_project_and_language_shares_one_folder_and_one_number(self):
        from pvharness.core.simulation import latest_number, of_project
        require_reference_project()
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "simulations"
            one, other = copy_project(Path(temp) / "a"), copy_project(Path(temp) / "b")
            write_json(other / "project.json", {**read_json(other / "project.json"), "id": "another-project"})
            run = lambda directory, language: simulate(Project.load(directory), Registry.discover(), language,
                                                       draw_figures=False, transport=OfflineTransport(), root=root)
            first, second, third = run(one, "es"), run(other, "es"), run(one, "en")
            self.assertEqual([first.number, second.number, third.number], [1, 2, 3])
            self.assertEqual([p.name for p in root.glob("sim-*")], ["sim-001", "sim-002", "sim-003"])
            self.assertEqual([p.name for p in of_project(root, Project.load(one).id)], ["sim-001", "sim-003"])
            self.assertEqual(latest_number(Project.load(other), root), 2)
            self.assertIn("Primera simulación", (second.directory / "LEEME.md").read_text(encoding="utf-8"))
            self.assertNotIn("First simulation", (third.directory / "README.md").read_text(encoding="utf-8"))
