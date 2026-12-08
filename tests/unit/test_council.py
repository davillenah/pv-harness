import tempfile
import unittest

from pvharness.core.council import (ACCEPTED, NOT_HELD, PROPOSED, REJECTED, Council, brief, missing_sections,
                                    problem_of, untagged_disagreements, without_problem)
from pvharness.core.errors import CouncilError


def text(idea, demand):
    return f"{idea}\n\n## Problem\nThe design is not proven.\n\n## New demands\n- {demand}"


class ProblemSectionTest(unittest.TestCase):
    PROBLEM = "The roof is unknown.\nThe load is invented."
    SUMMARY = ("Keep it.\n\n## Problem\n" + PROBLEM + "\n\n## Solution\n- wait\n\n## New demands\n- state the slope")

    def test_the_problem_is_taken_apart_from_the_proposal(self):
        self.assertEqual(problem_of(self.SUMMARY), self.PROBLEM)
        rest = without_problem(self.SUMMARY)
        self.assertNotIn("roof is unknown", rest)
        self.assertIn("## Solution", rest)
        self.assertIn("state the slope", rest)

    def test_a_proposal_without_problem_keeps_all_its_text(self):
        plain = "Keep it.\n\n## New demands\n- a"
        self.assertEqual(problem_of(plain), "")
        self.assertEqual(without_problem(plain), plain)


class CouncilTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.council = Council(directory.name)

    def propose(self, idea="first idea", demand="verify the anchorage", simulation=1, system="on-grid"):
        return self.council.propose(system, simulation, text(idea, demand), "2026-01-01")

    def test_a_proposal_waits_for_the_decision_of_the_user(self):
        self.assertEqual(self.council.state("on-grid", 1), NOT_HELD)
        self.propose()
        self.assertEqual(self.council.state("on-grid", 1), PROPOSED)
        with self.assertRaisesRegex(CouncilError, "already"):
            self.propose("second idea", "verify the earthing")
        self.council.decide("on-grid", 1, ACCEPTED)
        self.assertEqual(self.council.state("on-grid", 1), ACCEPTED)

    def test_every_simulation_needs_its_own_debate(self):
        self.propose()
        self.council.decide("on-grid", 1, ACCEPTED)
        self.assertEqual(self.council.state("on-grid", 2), NOT_HELD)
        self.assertEqual(self.council.state("off-grid", 1), NOT_HELD)

    def test_each_debate_is_more_demanding_than_the_previous_ones(self):
        self.propose()
        with self.assertRaisesRegex(CouncilError, "more demanding"):
            self.propose("second idea", "Verify the anchorage.", simulation=2)
        with self.assertRaisesRegex(CouncilError, "more demanding"):
            self.council.propose("on-grid", 2, "no demands at all\n\n## Problem\nx", "2026-01-01")
        self.propose("second idea", "verify the earthing", simulation=2)
        self.assertEqual(self.council.demands("on-grid"), ["verify the anchorage", "verify the earthing"])

    def test_a_rejection_needs_a_reason_and_a_different_proposal(self):
        self.propose()
        with self.assertRaisesRegex(CouncilError, "reason"):
            self.council.decide("on-grid", 1, REJECTED)
        self.council.decide("on-grid", 1, REJECTED, "too costly")
        with self.assertRaisesRegex(CouncilError, "already rejected"):
            self.propose()
        self.assertEqual(self.propose("another idea", "bound the cost")["id"], 2)

    def test_a_proposal_without_problem_is_refused(self):
        for body in ("idea\n\n## New demands\n- a", "idea\n\n## Problem\n\n## New demands\n- a"):
            with self.assertRaisesRegex(CouncilError, "Problem"):
                self.council.propose("on-grid", 1, body, "2026-01-01")

    def test_a_demand_on_a_number_without_check_gets_a_warning_not_a_refusal(self):
        def markers(entry):
            return [w for w in entry["warnings"] if "marker" in w]

        self.assertEqual(len(markers(self.propose(demand="raise P90 production"))), 1)
        self.assertEqual(markers(self.propose("other", "raise P90 [check: production.p90 >= 5]", simulation=2)), [])
        self.assertEqual(markers(self.propose("third", "describe the access", simulation=3)), [])

    def test_nothing_is_decided_without_a_proposal(self):
        with self.assertRaises(CouncilError):
            self.council.decide("on-grid", 1, ACCEPTED)
        with self.assertRaises(CouncilError):
            self.council.propose("on-grid", 1, "   ", "2026-01-01")

    def test_the_brief_carries_demands_open_matters_results_and_earlier_proposals(self):
        self.propose()
        self.council.decide("on-grid", 1, REJECTED, "too costly")
        content = brief("on-grid", 2, dict(blockers=dict(wind=["capacity unknown"])),
                        dict(modules=[dict(outputs=[dict(name="layout.count", value=4, unit="-"),
                                                    dict(name="site.latitude", value=1.5, unit="deg")])]),
                        self.council.proposals(), self.council.demands("on-grid"))
        for expected in ("verify the anchorage", "wind: capacity unknown", "layout.count: 4",
                         "[rejected] first idea", "too costly", "more demanding"):
            self.assertIn(expected, content)
        self.assertNotIn("latitude", content)


class BriefRowsTest(unittest.TestCase):
    def test_the_brief_carries_the_rows_and_the_fit_of_the_selected_module(self):
        outputs = [dict(name="layout.rows", value=4, unit="-"), dict(name="layout.row_pitch", value=3.265, unit="m"),
                   dict(name="layout.projected_width", value=9.5, unit="m"),
                   dict(name="pv_module.id", value="M1"), dict(name="layout.configuration", value="Portrait"),
                   dict(name="fit.modules", value=dict(M1=dict(Portrait=dict(rows=4, count=40, row_step_m=3.265,
                                                                             admissible=True))))]
        content = brief("on-grid", 1, dict(blockers={}), dict(modules=[dict(outputs=outputs)]), [], [])
        for expected in ("layout.rows: 4", "layout.row_pitch: 3.265 m", "layout.projected_width: 9.5 m",
                         "rows=4, count=40, row_step_m=3.265"):
            self.assertIn(expected, content)
        self.assertNotIn("admissible=", content)


class SynthesisTraceabilityTest(unittest.TestCase):
    FULL = ("Idea.\n\n## Problem\nx\n\n## Known\n- a\n\n## Assumed\n- b\n\n## Missing data\n- c\n\n## Risks\n- d\n\n"
            "## Alternatives\n- e\n\n## Disagreements\n- [closed] f\n- [open] g\n- [strategic] h\n\n"
            "## Decision asked\n- i\n\n## New demands\n- verify the anchorage")

    def test_a_complete_synthesis_raises_no_warning(self):
        self.assertEqual(missing_sections(self.FULL), [])
        self.assertEqual(untagged_disagreements(self.FULL), [])

    def test_missing_sections_and_untagged_disagreements_are_named(self):
        poor = "Idea.\n\n## Problem\nx\n\n## Disagreements\n- the layout\n- [open] data\n\n## New demands\n- a"
        self.assertEqual(missing_sections(poor), ["known", "assumed", "missing data", "risks", "alternatives",
                                                  "decision asked"])
        self.assertEqual(untagged_disagreements(poor), ["the layout"])

    def test_the_warnings_travel_with_the_proposal_and_never_block_it(self):
        with tempfile.TemporaryDirectory() as folder:
            council = Council(folder)
            poor = council.propose("on-grid", 1, text("idea", "verify the anchorage"), "2026-01-01")
            full = council.propose("on-grid", 2, self.FULL.replace("verify the anchorage", "verify the earthing"),
                                   "2026-01-02")
        self.assertTrue(any("'known'" in warning for warning in poor["warnings"]))
        self.assertEqual(full["warnings"], [])


if __name__ == "__main__":
    unittest.main()
