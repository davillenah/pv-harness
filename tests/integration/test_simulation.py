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
from pvharness.core.simulation import existing, simulate
from pvharness.core.storage import read_json, write_json
from tests.support import ROOT, copy_project, require_reference_project

OFF_GRID = ("solar-resource", "module-selection", "array-layout", "wind-action", "shading", "energy-storage")


class SimulationTest(unittest.TestCase):
    def setUp(self):
        require_reference_project()
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.directory = copy_project(Path(directory.name))

    def simulate(self, **changes):
        project = dataclasses.replace(Project.load(self.directory), **changes)
        return simulate(project, Registry.discover(), draw_figures=False, transport=OfflineTransport())

    def test_simulations_are_numbered_and_show_only_what_the_user_receives(self):
        first, second = self.simulate(), self.simulate()
        self.assertEqual((first.directory.name, second.directory.name), ("sim-001", "sim-002"))
        visible = sorted(p.name for p in second.directory.iterdir() if not p.name.startswith("."))
        self.assertEqual(visible[0], "01_Recurso_Solar")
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
        updated = refresh(Project.load(self.directory), Registry.discover(), 1)
        self.assertNotIn("council", updated["blockers"])
        self.assertTrue((first.directory / INTERNAL / "council" / "proposal.md").is_file())
        self.assertNotIn("Consejo de soluciones", (first.directory / "LEEME.md").read_text(encoding="utf-8"))
        second = self.simulate()
        self.assertIn("council", second.status["blockers"])
        self.assertIn("verify the anchorage",
                      (second.directory / INTERNAL / "council" / "brief.md").read_text(encoding="utf-8"))

    def test_a_failed_run_leaves_no_folder(self):
        (self.directory / "inputs" / "wind-action.json").unlink()
        with self.assertRaises(Exception):
            self.simulate()
        self.assertEqual(existing(self.directory / "simulaciones"), [])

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


if __name__ == "__main__":
    unittest.main()
