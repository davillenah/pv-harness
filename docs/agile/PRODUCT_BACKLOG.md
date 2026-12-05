# Product backlog

Single list of pending work. `US` is a user story, `CHG` a change left open by an earlier modification.
Priority: 1 highest. Status: open, in progress, blocked, done. No project data here.

## Epics
- E1 Correct and complete calculation reports.
- E2 Governance and traceability.
- E3 Deliverables: equipment lists, and data for other harnesses.
- E4 Contracts and integrations.

This harness resolves the whole design, including layout and placement. Out of scope: single-line and multi-line
diagrams, 2D drawings, 3D modelling and any use of CAD or BIM tools or MCP servers. An independent harness does
that and only receives data through the communication contract.

## Items
| ID | Epic | Title | Impact | Affected | Priority | Status |
|---|---|---|---|---|---|---|
| US-001 | E2 | Governance files, agile documents and privacy check | traceability | repository root, `docs/agile` | 1 | done |
| US-002 | E2 | Skills, rules, hooks and verifier agent | repeatable workflow | `.claude` | 2 | done |
| US-003 | E4 | Contract and input schemas | early rejection of bad data | `schemas` | 3 | done |
| US-004 | E4 | Continuous integration | integration | `.github` | 3 | done |
| US-005 | E3 | Equipment and cable lists from the published outputs | deliverable | `equipment_lists` | 3 | done |
| US-006 | E3 | Complete design handover to the independent CAD/BIM harness, with every module position and string | drawings and models are made elsewhere | engine, layout, DC design | 2 | done |
| CHG-001 | E1 | Hand-annotated site photo of the solar memo shows an outdated azimuth | wrong figure in a report | private project assets | 1 | blocked |
| CHG-002 | E1 | Sequence image of the solar memo exists only in Spanish | English report shows Spanish | private project assets | 3 | open |
| CHG-003 | E1 | Annex figure descriptions are file-like and lack accents | readability | module templates | 2 | open |
| CHG-004 | E1 | English translation not reviewed by a person | risk of wording errors | `template.en.md`, translations | 2 | open |
| CHG-005 | E1 | Method sentences of some templates assume one kind of installation | reuse on other projects | module templates | 2 | open |
| CHG-006 | E1 | Reference added to the economic memo not checked against the document | traceability | `economic_evaluation` | 2 | open |
| CHG-007 | E4 | Most tests are skipped without a private project | weak checks on a clean clone | `tests` | 2 | open |
| CHG-008 | E1 | Shading and DC studies space the modules evenly instead of using the layout positions | cable lengths and shade per module are estimates | `shading`, `dc_design` | 2 | open |
| CHG-009 | E3 | The reports still draw a simplified single-line figure; decide whether the drawing harness replaces it | overlap with the drawing harness | `shared/single_line.py` | 3 | open |
| CHG-010 | E3 | The quotation spreadsheet of the owner is not filled: its blank form was not found; lists are Markdown and CSV | manual transfer | `equipment_lists` | 3 | blocked |
| CHG-011 | E4 | Input schemas are checked by tests, not by the pipeline | bad structure is reported only by the parameter classes | `core/pipeline.py` | 3 | open |
