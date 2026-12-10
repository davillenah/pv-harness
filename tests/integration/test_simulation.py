import dataclasses
import os
import shutil
import tempfile
import unittest
from pathlib import Path

from pvharness.core.project import home
from pvharness.core.council import ACCEPTED, Council
from pvharness.core.simulation import refresh
from pvharness.core.errors import CouncilError, DependencyError
from pvharness.core.hidden import INTERNAL
from pvharness.core.project import Project
from pvharness.core.registry import Registry
from pvharness.core.services import OfflineTransport
from pvharness.core.simulation import (SIM_LANGUAGES, SIMULATIONS_VARIABLE, WORDS, _figures, _progress, existing, revise, simulate)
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

    def simulate(self, languages=SIM_LANGUAGES, **changes):
        changes_languages = languages
        project = dataclasses.replace(Project.load(self.directory), **changes)
        return simulate(project, Registry.discover(), draw_figures=False, transport=OfflineTransport(),
                        languages=changes_languages)

    def test_only_the_language_the_user_chose_is_produced(self):
        done = self.simulate(languages=None)
        self.assertEqual(sorted(p.name for p in done.directory.iterdir() if not p.name.startswith(".")), ["es"])
        self.assertEqual(sorted(p.name for p in (done.directory / INTERNAL / "build").iterdir() if p.is_dir()), ["es"])
        english = self.simulate(languages=None, language="en")
        self.assertEqual(sorted(p.name for p in english.directory.iterdir() if not p.name.startswith(".")), ["en"])
        self.assertTrue((english.directory / "en" / "README.md").is_file())
        with self.assertRaises(CouncilError):
            self.simulate(languages=("fr",))

    def test_a_revision_keeps_the_languages_of_its_simulation(self):
        first = self.simulate(languages=None)
        revise(Project.load(self.directory), Registry.discover(), first.number, "again", draw_figures=False,
               transport=OfflineTransport())
        self.assertEqual(sorted(p.name for p in first.directory.iterdir() if not p.name.startswith(".")), ["es"])

    def test_simulations_are_numbered_and_show_only_what_the_user_receives(self):
        first, second = self.simulate(), self.simulate()
        self.assertEqual((first.directory.name, second.directory.name), ("sim-001", "sim-002"))
        self.assertEqual(sorted(p.name for p in second.directory.iterdir() if not p.name.startswith(".")), ["en", "es"])
        visible = sorted(p.name for p in (second.directory / "es").iterdir())
        self.assertEqual(visible[:2], ["00_Bases_de_Diseno", "01_Recurso_Solar"])
        self.assertIn("14_Pliego_de_Especificaciones_Tecnicas", visible)
        self.assertEqual(visible[-1], "LEEME.md")
        english = sorted(p.name for p in (second.directory / "en").iterdir())
        self.assertIn("01_Solar_Resource", english)
        self.assertEqual(english[-1], "README.md")
        self.assertTrue((second.directory / INTERNAL / "build" / "en" / "exchange.json").is_file())
        self.assertEqual(len(list((second.directory / INTERNAL / "council").glob("brief.md"))), 1)
        for path in second.directory.rglob("*"):
            if INTERNAL not in path.parts:
                self.assertNotEqual(path.suffix, ".json", path)
        self.assertTrue((second.directory / INTERNAL / "build" / "es" / "exchange.json").is_file())
        if os.name == "nt":
            self.assertTrue((second.directory / INTERNAL).stat().st_file_attributes & 2)
        self.assertNotIn("Primera simulación", (second.directory / "es" / "LEEME.md").read_text(encoding="utf-8"))
        self.assertEqual((second.directory.parent / ".gitignore").read_text(encoding="utf-8").strip(), "*")

    def test_the_council_is_a_stage_of_every_simulation(self):
        first = self.simulate()
        self.assertEqual(first.status["state"], "draft")
        self.assertIn("council", first.status["blockers"])
        self.assertTrue((first.directory / INTERNAL / "council" / "brief.md").is_file())
        self.assertIn("Consejo de soluciones", (first.directory / "es" / "LEEME.md").read_text(encoding="utf-8"))
        council = Council(self.directory)
        system = Project.load(self.directory).system_type
        council.propose(system, 1, "keep the design\n\n## Problem\nThe roof load is unknown.\n\n## New demands\n- verify the anchorage", "2026-01-01")
        council.decide(system, 1, ACCEPTED)
        updated = refresh(Project.load(self.directory), Registry.discover(), 1)
        self.assertNotIn("council", updated["blockers"])
        self.assertTrue((first.directory / INTERNAL / "council" / "proposal.md").is_file())
        english = (first.directory / "en" / "README.md").read_text(encoding="utf-8")
        self.assertIn("Proposal accepted.", english)
        summary = (first.directory / "es" / "LEEME.md").read_text(encoding="utf-8")
        self.assertNotIn("Consejo de soluciones", summary)
        self.assertIn("Propuesta aceptada.", summary)
        self.assertIn("keep the design", summary)
        self.assertIn("The roof load is unknown.", summary)
        self.assertNotIn("no redactó el problema", summary)
        second = self.simulate()
        self.assertIn("council", second.status["blockers"])
        self.assertIn("verify the anchorage",
                      (second.directory / INTERNAL / "council" / "brief.md").read_text(encoding="utf-8"))

    def test_a_failed_run_leaves_no_folder(self):
        (home(self.directory) / "inputs" / "wind-action.json").unlink()
        with self.assertRaises(Exception):
            self.simulate()
        self.assertEqual(existing(self.root), [])

    def test_an_off_grid_project_runs_its_own_chain(self):
        write_json(home(self.directory) / "inputs" / "energy-storage.json",
                   read_json(ROOT / "src" / "pvharness" / "modules" / "energy_storage" / "example.es.json"))
        write_json(home(self.directory) / "inputs" / "i18n" / "en" / "energy-storage.json",
                   read_json(ROOT / "src" / "pvharness" / "modules" / "energy_storage" / "example.en.json"))
        done = self.simulate(modules=OFF_GRID, system_type="off-grid")
        self.assertTrue((done.directory / "es" / "15_Almacenamiento_y_Autonomia").is_dir())
        self.assertEqual(done.status["state"], "draft")
        self.assertIn("off-grid", (done.directory / "es" / "LEEME.md").read_text(encoding="utf-8"))

    def test_grid_studies_are_refused_off_grid(self):
        with self.assertRaisesRegex(DependencyError, "electrical-design"):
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

    def test_progress_compares_engineering_outputs_only(self):
        exchange = {"modules": [{"outputs": [
            {"name": "catalogue.power", "value": 1}, {"name": "fit.margin", "value": 2},
            {"name": "site.echo", "value": 3, "origin": "input"},
            {"name": "x.declared", "value": 4, "origin": "declared"},
            {"name": "production.annual", "value": 5, "origin": "calculated"}]}]}
        self.assertEqual(_figures(exchange), {"production.annual": 5})

    def test_a_renamed_key_meets_its_new_name_and_removed_keys_take_one_line(self):
        def exchange(*outputs):
            return {"modules": [{"outputs": [{"name": n, "value": v} for n, v in outputs]}]}
        with tempfile.TemporaryDirectory() as folder:
            build = Path(folder)
            build.mkdir(parents=True, exist_ok=True)
            write_json(build / "status.json", dict(state="draft", blockers={}))
            write_json(build / "exchange.json", exchange(("shading.rows_loss", 2.0), ("array.module_count", 10),
                                                         ("array.dc_power", 5.0)))
            words = WORDS["en"]
            rows = _progress(build, exchange(("rows.loss", 3.0)), dict(state="draft", blockers={}), words)
        self.assertIn(("rows.loss", "2", "3"), rows)
        self.assertEqual(rows[-1], (words["removed"], "array.module_count, array.dc_power", words["none"]))
        self.assertFalse([r for r in rows if r[0].startswith(("array.", "shading."))])


class GlobalNumberingTest(unittest.TestCase):
    def test_every_project_and_language_shares_one_folder_and_one_number(self):
        from pvharness.core.simulation import latest_number, of_project
        require_reference_project()
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "simulations"
            one, other = copy_project(Path(temp) / "a"), copy_project(Path(temp) / "b")
            write_json(home(other) / "project.json", {**read_json(home(other) / "project.json"), "id": "another-project"})
            run = lambda directory, _language: simulate(Project.load(directory), Registry.discover(),
                                                        draw_figures=False, transport=OfflineTransport(), root=root)
            first, second, third = run(one, "es"), run(other, "es"), run(one, "en")
            self.assertEqual([first.number, second.number, third.number], [1, 2, 3])
            self.assertEqual([p.name for p in root.glob("sim-*")], ["sim-001", "sim-002", "sim-003"])
            self.assertEqual([p.name for p in of_project(root, Project.load(one).id)], ["sim-001", "sim-003"])
            self.assertEqual(latest_number(Project.load(other), root), 2)
            self.assertIn("Primera simulación", (second.directory / "es" / "LEEME.md").read_text(encoding="utf-8"))
            self.assertIn("First simulation", (second.directory / "en" / "README.md").read_text(encoding="utf-8"))
            self.assertNotIn("First simulation", (third.directory / "en" / "README.md").read_text(encoding="utf-8"))


class RevisionTest(SimulationTest):
    """Same set-up as the simulation tests; the inherited tests run again, harmless and cheap enough to skip."""
    test_simulations_are_numbered_and_show_only_what_the_user_receives = None
    test_the_council_is_a_stage_of_every_simulation = None
    test_a_failed_run_leaves_no_folder = None
    test_an_off_grid_project_runs_its_own_chain = None
    test_grid_studies_are_refused_off_grid = None

    def revise(self, number, reason=""):
        return revise(Project.load(self.directory), Registry.discover(), number, reason, draw_figures=False,
                      transport=OfflineTransport(), root=self.root)

    def decide(self, number):
        system = Project.load(self.directory).system_type
        council = Council(self.directory)
        council.propose(system, number, "keep\n\n## Problem\nThe roof.\n\n## New demands\n- verify it", "2026-01-01")
        council.decide(system, number, ACCEPTED)
        refresh(Project.load(self.directory), Registry.discover(), number)

    def test_a_revision_keeps_number_and_council_and_replaces_the_content(self):
        first = self.simulate()
        self.decide(1)
        stray = first.directory / "es" / "own-notes.txt"
        stray.write_text("mine", encoding="utf-8")
        memo = first.directory / "es" / "01_Recurso_Solar"
        (memo / "leftover.txt").write_text("old", encoding="utf-8")
        brief = first.directory / INTERNAL / "council" / "brief.md"
        brief.write_text("stale", encoding="utf-8")
        done = self.revise(1, "wind updated")
        self.assertEqual((done.number, done.directory), (1, first.directory))
        self.assertEqual([p.name for p in self.root.glob("sim-*")], ["sim-001"])
        self.assertFalse(list(self.root.glob(".building-*")))
        self.assertTrue(stray.is_file())
        self.assertFalse((memo / "leftover.txt").exists())
        self.assertTrue((first.directory / "en" / "README.md").is_file())
        self.assertNotEqual(brief.read_text(encoding="utf-8"), "stale")
        self.assertEqual(Council(self.directory).state(Project.load(self.directory).system_type, 1), ACCEPTED)
        self.assertNotIn("council", done.status["blockers"])
        self.assertIn("Propuesta aceptada.", (first.directory / "es" / "LEEME.md").read_text(encoding="utf-8"))
        rounds = read_json(first.directory / INTERNAL / "rounds.json")
        self.assertEqual([r["round"] for r in rounds], [1, 2])
        self.assertEqual(rounds[1]["reason"], "wind updated")
        self.assertEqual(sorted(rounds[1]["open"]), ["en", "es"])
        self.assertEqual(sorted(rounds[1]["status"]), ["en", "es"])

    def test_progress_compares_with_the_previous_simulation_not_the_previous_round(self):
        self.simulate()
        second = self.simulate()
        self.revise(2)
        summary = (second.directory / "es" / "LEEME.md").read_text(encoding="utf-8")
        self.assertNotIn("Primera simulación", summary)
        self.assertIn("Estado", summary)
        self.revise(1)
        self.assertIn("Primera simulación", (self.root / "sim-001" / "es" / "LEEME.md").read_text(encoding="utf-8"))

    def test_a_simulation_of_the_old_layout_is_archived_before_the_new_layout_is_published(self):
        first = self.simulate()
        target, internal = first.directory, first.directory / INTERNAL
        old = target / "01_Recurso_Solar"
        old.mkdir()
        (old / "memo.md").write_text("old", encoding="utf-8")
        (target / "LEEME.md").write_text("old summary", encoding="utf-8")
        shutil.rmtree(target / "es")
        shutil.rmtree(target / "en")
        shutil.move(str(internal / "build" / "es"), str(internal / "build_es"))
        shutil.rmtree(internal / "build")
        shutil.move(str(internal / "build_es"), str(internal / "build"))
        record = read_json(internal / "simulation.json")
        write_json(internal / "simulation.json", dict(language="es", project=record["project"],
                                                      modules=record["modules"]["es"]))
        (internal / "rounds.json").unlink()
        self.revise(1)
        archive = internal / "archive-old-layout"
        self.assertEqual((archive / "01_Recurso_Solar" / "memo.md").read_text(encoding="utf-8"), "old")
        self.assertEqual((archive / "LEEME.md").read_text(encoding="utf-8"), "old summary")
        self.assertTrue((archive / "build" / "status.json").is_file())
        self.assertEqual(sorted(p.name for p in target.iterdir() if p.name != INTERNAL), ["en", "es"])
        rounds = read_json(internal / "rounds.json")
        self.assertEqual([r["round"] for r in rounds], [1, 2])
        self.assertEqual(rounds[0]["reason"], "original run (old layout)")

    def test_a_previous_simulation_in_the_old_layout_still_gives_the_progress(self):
        first = self.simulate()
        internal = first.directory / INTERNAL
        shutil.move(str(internal / "build" / "es"), str(internal / "build_es"))
        shutil.rmtree(internal / "build")
        shutil.move(str(internal / "build_es"), str(internal / "build"))
        record = read_json(internal / "simulation.json")
        write_json(internal / "simulation.json", dict(language="es", project=record["project"],
                                                      modules=record["modules"]["es"]))
        second = self.simulate()
        self.assertNotIn("Primera simulación", (second.directory / "en" / "README.md").read_text(encoding="utf-8"))
        self.assertIn("State", (second.directory / "en" / "README.md").read_text(encoding="utf-8"))

    def test_a_failed_revision_leaves_the_simulation_as_it_was(self):
        first = self.simulate()
        before = sorted(str(p.relative_to(first.directory)) for p in first.directory.rglob("*"))
        (home(self.directory) / "inputs" / "wind-action.json").unlink()
        with self.assertRaises(Exception):
            self.revise(1)
        self.assertEqual(before, sorted(str(p.relative_to(first.directory)) for p in first.directory.rglob("*")))
        self.assertFalse(list(self.root.glob(".building-*")))

    def test_only_a_simulation_of_the_project_can_be_revised(self):
        self.simulate()
        with self.assertRaisesRegex(Exception, "cannot be revised"):
            self.revise(7)


if __name__ == "__main__":
    unittest.main()
