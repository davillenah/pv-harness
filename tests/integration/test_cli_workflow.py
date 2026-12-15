"""The documented commands of a project's life, typed as a user types them, in temporary copies of an example."""
import contextlib
import io
import os
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from pvharness import cli
from pvharness.core.storage import read_json, write_json
from tests.integration.test_examples import EXAMPLES, SyntheticTransport

PROPOSAL_WITH_ALL_SECTIONS = PROPOSAL = "Keep the rack as it is.\n\n## Problem\nThe anchorage is not proven.\n\n## New demands\n- verify the anchorage\n"


def command(*arguments):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = cli.main([str(a) for a in arguments])
    return code, out.getvalue(), err.getvalue()


class WorkflowTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.project = self.root / "p"
        shutil.copytree(EXAMPLES / "carport", self.project,
                        ignore=shutil.ignore_patterns("build", "cache", "simulaciones", "simulations"))
        patches = [mock.patch.dict(os.environ, {"PVHARNESS_SIMULATIONS": str(self.root / "sims")}),
                   mock.patch.object(cli, "OfflineTransport", SyntheticTransport)]
        for patch in patches:
            patch.start()
            self.addCleanup(patch.stop)

    def simulate(self, *extra):
        return command("simulate", self.project, "--no-figures", "--offline", "--lang", "es", *extra)

    def test_simulate_creates_the_next_numbered_simulation(self):
        code, out, _ = self.simulate()
        self.assertEqual(code, 0)
        self.assertIn("simulation 001", out)
        self.assertTrue(any((self.root / "sims").glob("*001*")) or any((self.root / "sims").rglob("*001*")))
        self.assertIn("simulation 002", self.simulate()[1])

    def test_a_reason_without_revise_is_refused(self):
        code, _, err = self.simulate("--reason", "why")
        self.assertEqual(code, 1)
        self.assertIn("--reason is only used with --revise", err)

    def test_revising_a_simulation_that_does_not_exist_is_an_error_not_a_trace(self):
        code, _, err = self.simulate("--revise", "7", "--reason", "again")
        self.assertEqual(code, 1)
        self.assertTrue(err.startswith("error:"))

    def test_council_proposal_and_decision_follow_a_simulation(self):
        self.simulate()
        proposal = self.root / "proposal.md"
        proposal.write_text(PROPOSAL, encoding="utf-8")
        code, out, _ = command("council", self.project, "propose", proposal)
        self.assertEqual(code, 0)
        self.assertIn("waiting for the decision of the user", out)
        code, out, _ = command("council", self.project)
        self.assertIn("proposed", out)
        code, out, _ = command("council", self.project, "decide", "accepted", "--reason", "agreed")
        self.assertEqual(code, 0)
        self.assertIn("accepted", out)
        self.assertIn("demands in force: 1", command("council", self.project)[1])

    def test_a_decision_without_a_proposal_is_an_error_not_a_trace(self):
        self.simulate()
        code, _, err = command("council", self.project, "decide", "accepted")
        self.assertEqual(code, 1)
        self.assertTrue(err.startswith("error:"))

    def test_a_proposal_file_that_does_not_exist_is_an_error_not_a_trace(self):
        self.simulate()
        code, _, err = command("council", self.project, "propose", self.root / "none.md")
        self.assertEqual(code, 1)
        self.assertTrue(err.startswith("error:"))

    def test_new_creates_a_blank_project_that_lists_what_to_fill_in(self):
        target = self.root / "blank"
        code, out, _ = command("new", target)
        self.assertEqual(code, 0)
        self.assertIn("values to fill in", out)
        self.assertTrue((target / ".pvharness" / "project.json").is_file())
        code, missing, _ = command("missing", target)
        self.assertEqual(code, 0)
        self.assertNotRegex(missing, r"(?m)^0 empty values")  # a total such as 1090 is not zero

    def test_new_from_a_project_keeps_the_modules_it_holds_data_for(self):
        # a module the installation leaves out (the carport has no shading study) has no input file and is not copied
        target = self.root / "copy"
        code, _, _ = command("new", target, "--from", self.project)
        self.assertEqual(code, 0)
        source = read_json(self.project / ".pvharness" / "project.json")["modules"]
        kept = read_json(target / ".pvharness" / "project.json")["modules"]
        held = [m for m in source if (self.project / ".pvharness" / "inputs" / f"{m}.json").is_file()]
        self.assertEqual(kept, held)
        self.assertLess(len(kept), len(source))

    def test_new_over_an_existing_project_is_an_error_not_a_trace(self):
        code, _, err = command("new", self.project)
        self.assertEqual(code, 1)
        self.assertTrue(err.startswith("error:"))

    def test_import_lists_an_envelope_once(self):
        envelope = self.root / "envelope.json"
        write_json(envelope, {"contract_version": "1.0"})
        first = command("import", self.project, envelope)
        second = command("import", self.project, envelope)
        self.assertEqual((first[0], second[0]), (0, 0))
        self.assertEqual((first[1].strip(), second[1].strip()), ("imported", "already imported"))

    def test_schemas_are_written_where_asked_and_not_in_the_harness(self):
        target = self.root / "schemas"
        with mock.patch.object(cli, "INPUT_SCHEMAS", target):
            code, out, _ = command("schemas", self.project)
        self.assertEqual(code, 0)
        self.assertIn("written:", out)
        self.assertTrue(list(target.glob("*.schema.json")))

    def test_migrate_of_a_project_already_hidden_is_an_error_not_a_trace(self):
        code, _, err = command("migrate", self.project)
        self.assertEqual(code, 1)
        self.assertTrue(err.startswith("error:"))


class RevisionAndCouncilTest(WorkflowTest):
    def propose(self, text=PROPOSAL):
        file = self.root / "proposal.md"
        file.write_text(text, encoding="utf-8")
        return command("council", self.project, "propose", file)

    def test_revising_a_simulation_keeps_its_number_and_records_the_reason(self):
        self.simulate()
        code, out, _ = self.simulate("--revise", "1", "--reason", "new wind data")
        self.assertEqual(code, 0)
        self.assertIn("simulation 001", out)
        self.assertNotIn("simulation 002", out)
        self.assertNotIn("simulation 002", self.simulate("--revise", "1", "--reason", "again")[1])
        self.assertEqual([p.name for p in (self.root / "sims").iterdir() if p.name.startswith("sim-")], ["sim-001"])

    def test_the_second_decision_on_one_proposal_is_refused(self):
        self.simulate()
        self.propose()
        self.assertEqual(command("council", self.project, "decide", "rejected", "--reason", "no")[0], 0)
        code, _, err = command("council", self.project, "decide", "accepted")
        self.assertEqual(code, 1)
        self.assertIn("no proposal is waiting for a decision", err)

    def test_demands_are_in_force_only_once_the_user_accepted_the_proposal(self):
        self.simulate()
        self.propose(PROPOSAL_WITH_ALL_SECTIONS)
        self.assertIn("demands in force: 0", command("council", self.project)[1])  # proposed, not decided
        command("council", self.project, "decide", "accepted")
        self.assertIn("demands in force: 1", command("council", self.project)[1])

    def test_a_rejected_proposal_needs_its_reason_and_adds_no_demands(self):
        self.simulate()
        self.propose(PROPOSAL_WITH_ALL_SECTIONS)
        code, _, err = command("council", self.project, "decide", "rejected")
        self.assertEqual(code, 1)
        self.assertIn("needs its reason", err)
        self.assertEqual(command("council", self.project, "decide", "rejected", "--reason", "no")[0], 0)
        self.assertIn("demands in force: 0", command("council", self.project)[1])

    def test_an_empty_proposal_is_an_error_not_a_trace(self):
        self.simulate()
        code, _, err = self.propose("   " + chr(10))
        self.assertEqual(code, 1)
        self.assertIn("the proposal is empty", err)

    def test_a_proposal_without_a_problem_section_is_refused_and_says_why(self):
        self.simulate()
        code, _, err = self.propose("Keep it as it is." + chr(10))
        self.assertEqual(code, 1)
        self.assertIn("## Problem", err)

    def test_nothing_changes_in_the_inputs_when_the_council_decides(self):
        self.simulate()
        before = {p: p.read_bytes() for p in (self.project / ".pvharness" / "inputs").glob("*.json")}
        self.propose()
        command("council", self.project, "decide", "accepted")
        self.assertEqual(before, {p: p.read_bytes() for p in (self.project / ".pvharness" / "inputs").glob("*.json")})


if __name__ == "__main__":
    unittest.main()
