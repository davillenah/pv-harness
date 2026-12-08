---
name: delivery-gate
description: Close the quality loop before handing any delivery (real project or simulation) to the user: the delivery auditor reviews, internal agents adjust, repeat until OK. Use after the council proposal is accepted, and before delivering documents of any project.
---

# Delivery gate

Applies to every project, real or simulated. The user receives a delivery only after `delivery-auditor` answers `OK`.

1. Start `delivery-auditor` (Opus, medium) on the delivery: the documents, the internal documentation, the problem and
   the accepted proposal.
2. `NOT OK`: give each adjustment to the agent it names.
   - `developer` (Sonnet, medium): code, templates, wording, tests. Golden files only with
     `python -B -m tests.golden.update`, with the diff explained. A real project's data is never edited by an agent:
     inputs change only on a decision of the user.
   - `researcher` (Haiku, low, at most two): a missing fact, recorded in `knowledge/research.json`.
   - A decision only the user can take stays a question for the user.
   - Gaps with no module are logged in `docs/agile/` (`CHG-`/`FND-`).
3. Run the full tests and `python tools/check_privacy.py`. If documents changed, run the project again (a simulation
   is run again with `python harness.py simulate <project> --revise NNN --reason "round N: ..."`: same folder, same
   number, same council, a new round in `.pvharness/rounds.json`; never a new number).
4. The auditor passes three times in all: pass, adjust, run again, three times, and the third pass answers `OK`. A
   pass that finds nothing still counts. If the third is not `OK`, tell the user what blocks.
5. `OK`: report to the user what was found, what was adjusted, what stays open and the auditor's `OK`, and ask for the
   user's approval.
6. With the user's approval the council verifies the result: `OK`, or adjustments that go back to step 2 (pipeline run,
   auditor, user again).
7. The deliverable is issued only when the council is `OK` and the user is `OK`. Neither one alone is enough.

An accepted proposal and an `OK` are not an approval of the engineering: a licensed professional signs.
