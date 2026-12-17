# Sprint log

Entries up to 2026-12-17. Every later entry is its own file in `sprint-log/`; `python tools/sprint_log.py` prints the whole log.

## 2026-12-05
- Governance, agile documents and privacy check (US-001).
- Rules, skills, hook, verifier agent, stories and requirements (US-002).
- Decision: diagrams, 2D drawings and 3D modelling belong to another harness, and so do CAD and
  BIM tools and MCP servers.
- Decision: no coordinator agent; the main session coordinates through the sprint loop.
- Equipment and cable lists, module placement and design handover (US-005, US-006).
- Schemas and continuous integration (US-003, US-004). No MCP server here, by decision.
- Impediment: most tests need a private project, so continuous integration runs only part of the suite (CHG-007).
- Technical specification for tendering (US-007); it declares the conditions that block its issue.
- Specification template made independent of the installation: project wording moved to the input clauses.
- User-defined implantation, blank project, clause library, optional studies and issue state (US-008 to US-012).
- Solution council, numbered simulations and off-grid and hybrid sizing (US-013 to US-015).
- Worldwide research stored by the experts, and a private library to learn from documents (US-016).
- English names rule, block study of the private library (one standard studied).
- Tables of the wind code extracted from page images to JSON, with consistency tests (US-017).
- Remaining tables of that code extracted (CHG-022); independent review left open (CHG-023).
- Review of the transcribed wind code by two agents against the page images; confirmed omissions corrected (FND-011).
- Document study in two stages: two readers, then two verifiers that correct (US-018).
- Solution council made a stage of the simulation (US-019); wind code editions compared before changing the module
  (CHG-019, FND-012).
- Wind module moved to the current code edition in both languages (US-020); open: CHG-024, CHG-025.
- Each simulation now has its own debate, stricter than the previous ones; rules 17 and 18 (US-019).
- Two simulations taken through the full council debate; open: CHG-026, CHG-027.
- Installation description, module gating and invented example projects (US-021, US-022); strength loads in the
  specification (CHG-024); open: CHG-028 to CHG-033.
- Native Windows OpenFOAM installed and tried in 2D, kept outside the repository (R-011, FND-015).
- Row spacing on horizontal surfaces and surfaces with their own plane (US-023, CHG-028); open: CHG-034 to CHG-036.
- Single phase AC design, residential electrical example and shade between rows (US-024); open: CHG-037 to CHG-039.
- Supply data of the main load, yearly demand coverage and value of a known tariff (US-025); reference data of
  another harness kept in the private library; open: CHG-040 to CHG-043.
- Phase wording in the AC and inverter templates, row pitch and surface planes in the layout report, fault bound at the
  supply transformers, supply voltage range of the load, text results in the council brief and installation choices in a
  blank project (CHG-026, CHG-032, CHG-035, CHG-037, CHG-043; CHG-042 partly); open: CHG-044.
- Report of the shade between rows and its deduction from production, English figure file names, descriptive annex
  captions, open matter where a method ignores user areas, and another installation per simulation level (CHG-003,
  CHG-033, CHG-038; CHG-014 and CHG-020 partly); golden files updated, only picture lines changed; open: CHG-045, CHG-046.
- Plane losses module for any fixed mounting, with obstacle shade declared or left open; the residential example reaches
  production (CHG-045; CHG-030 partly); open: CHG-047.
- Electrical, production and economic inputs in the ground and flat roof examples, a warning that follows the declared
  connection, and a consolidated report without the obstacle range (CHG-047; CHG-030, CHG-015 partly).
- Supply cable in the fault current bound (CHG-042).
- Wording chosen from the installation in the AC and inverter reports, with standards per country and a generic fallback
  (CHG-044; CHG-005 and CHG-031 partly); the reference reports are unchanged; open: CHG-048, CHG-049.
- Earthing arrangement in the AC report, connection wording in production, standards in DC, module positions in the
  shading study and P90 open without a source of variability (CHG-048, CHG-008, CHG-041; CHG-005 partly); open: CHG-050.
- Preliminary battery circuit module for off-grid and hybrid systems (CHG-016 partly).
- Irradiation of surfaces with their own plane, deducted in production (CHG-034 partly).
- Audit of the day's changes and correction of its findings (CHG-051 to CHG-062); open: CHG-063.
- Demands with a check on a published number, notice of invented data in example reports, solar study wording by
  mounting (CHG-027; CHG-063 partly).
- Second audit of the corrections and fix of its findings (tracker wording, diagrams, earth limit, skip reasons,
  demand checks, undescribed hybrid); open: CHG-064.
- Record keys in English, input structure warnings, invented data not handed over, DC open for other planes,
  stricter earth requirement open (CHG-020, CHG-011, CHG-046; CHG-064, CHG-012, CHG-034 partly).
- Layout plan drawn from user areas and a Poppler page renderer (CHG-014, CHG-021 partly).
- Reference of the economic report checked against the document (CHG-006). Remaining items need user files,
  verified methods or sources, a professional, or large new work.
- Two simulations debated by the council, proposals waiting for the user; open: CHG-065, CHG-066.
- Inverter comparison: superseded options left out, optional minimum DC/AC ratio, open matter for an oversized adoption (CHG-067); simulation summary shows the problem and the proposal.
- MC-01: generic solar memo (one wording per language, project wording in its own clauses), azimuth and sequence figures drawn by the harness in both languages, optional site image with figure numbers that follow it (CHG-001, CHG-002, CHG-063 solar part, CHG-005 and CHG-031 solar part).
- MC-01: neutral solar templates; previous wording kept as the AR- set, chosen by `project.template_prefix` (reference project uses it).
- Templates: one file per language, `template.es.md` and `template.en.md` (manifests, registry, simulation delivery, tests, docs updated).
- MC-01 checked in four quadrants (NW, NE, SW, SE): hemisphere-aware closed form, equator-facing reference azimuth, azimuth figure labels.
- Simulations: one folder `simulations/`, one global number, project id in the record; reference simulations 001-008 moved there (rule 20 in CLAUDE.md).
- MC-01: two research and audit agents. Fixed the optimum search (it refined around North whatever the best azimuth, so every northern site reported a wrong optimum), gamma = A - 180 in report and record, normal of the structure toward the equator, clamps for polar months and days, azimuth normalised, plateau tolerance of zero, claims of the generic template computed from the results, hidden verification block restored as a comment; CHG-068 and CHG-069 opened.
- No `workspace/` folder any more: the user hands over projects or asks for simulations; rule 14 rewritten, privacy tool forbids `simulations/` from being versioned.
- MC-02: audit by two agents. Eligibility now needs one module per string, cold Voc within the equipment limit and mechanical capacity over the declared design loads; validation of Voc, tilt range, empty candidates and score weights; row-spacing wording, orientation tables, load wording, standards and thermal constants are markers or clauses; figure and presenter work with any number of orientations; new optional fields (IEC 61730 class, bypass diodes, degradation, warranty, Voc margin, equipment limit, mounting temperature rise); string counts published also as `n_system`/`n_alternative`; CHG-070 opened; sim-030 and sim-031 run the ground-mounted example in es and en.
- Mountings and trackers: three research passes (R-014, R-015, R-016, the last one reading pvlib and the NREL report; it corrected the backtracking condition to cos R < GCR). Module selection can compute the cell temperature with the SAPM heat-loss set of the mounting (open rack, close mount, insulated back). New module `tracker-geometry` (horizontal single axis, flat ground): true tracking, backtracking, pitch and GCR, modules per tracker, field, rotation on the design days; example `ground-tracker`; CHG-071 to CHG-073 opened.
- Trackers, second pass: two low-effort research agents (R-017, R-018). Tilted axis, cross-axis slope, row shade, wind data as inputs, rotation figure, monthly irradiation on the moving plane (`hourly.mean_day` takes an orientation function), `planes.*` and `layout.*` published, the inverter study follows the moving plane; the wording of the inverter report is flagged for trackers. CHG-071 narrowed, CHG-072 reduced.
- Second audit fixes: earth resistance limit only for TT (R-019); connected modules (`inverter.modules`, `inverter.dc_power`) drive production, DC, AC and the documents, with both capacities as an open matter (R-020); trackers publish `layout.pitch`, `layout.configuration`, `layout.frame` and skip the modules without a method; production needs no load; document modules run without wind or shading studies; MC-02 states fit, not counts; row shade only in row-shading; wind reads the safety factor of the design basis; unread requirements and the dc-design reference flag removed. CHG-075 opened.
- Module memos restructured (CHG-076): new `module-fit` (FV-MC-02) models the physical fit of every candidate module and selects nothing; it owns the catalogue (`inputs/module-fit.json`, `shared/catalogue.py`) and publishes `catalogue.modules` and `fit.modules`; `module-selection` is FV-MC-03 and reads the fits instead of laying modules out (counts and kWp are quoted again); `array-layout` is FV-MC-03-L; examples, schemas, goldens and tests follow.
- Delivery audit adjustments: the council proposal needs a `## Problem` section and warns about numeric demands without `[check: ...]`; the progress table compares engineering outputs only (no catalogue, fit or input echoes), follows renamed contract keys and lists removed ones in one line; the council brief carries the rows (`layout.rows`, `layout.row_pitch`) and the fit of the selected module; the row pitch prints the same in the layout and row-shading memos (`formatting.row_pitch`); simulate skill updated; CHG-077 to CHG-086 logged.
- Delivery audit round 2: open demands of the council listed in the simulation summary (`[check]` evaluated, otherwise 'not verified by the engine'); optional export limit and response time in `grid` with open matters for an exporting project; `modules_present` facility (CHG-085 done); ground wording for the design basis; open matter for undefined economic indicators.
- Export limit and DC/AC sensitivity: ground-mounted example declares a fictitious limit; `inverter-selection` computes curtailment and a sensitivity table on the mean-day basis; `sizing-production` publishes `energy.curtailed` and shows production with and without the limit (CHG-080 partly, CHG-081).
- One question per module, second part (CHG-074): the layout owns the inverter position (`layout.inverter_position`, read by `dc-design`; examples declare it in `array-layout`); new `earthing-protection` memo FV-MC-08-P split from `ac-design` (earthing arrangement, residual current devices, earth resistance; numbers unchanged, `ac.max_earth_resistance` became `earthing.max_resistance`); `sensitivity_ratios` added by hand to the inverter-selection input schema; schemas of array-layout, dc-design and ac-design adjusted by hand, the new module schema added. The MC-04 versus module-fit check is logged in CHG-074 with what blocks it.
- Engineering gaps without a module: new `site-loads-foundations` (FV-MC-04-S) compares declared snow load with the module front test load, foundation tension and lateral tests by zone, flood level, corrosion declaration and natural frequency; nothing is assumed (every limit, factor and threshold is an input with its source, a missing one is an open matter); examples: ground-mounted with fictitious data, flat roof and pitched roof empty; `inverter-selection` reads optional `anti_islanding_reference` and `dc_rcd_type` per inverter (CHG-077, 078, 079, 082, 083 partly; CHG-087 logged).
- Library study of national solar documents: two readers and two verifiers for the solar atlas and the irradiation discs (both studied), and for the resource guide and the shading document a first pass limited to the pages a project needs (neither marked studied; most locality tables and other provinces unread). Atlas data period (1997 maps) and the capital city tilt tables stored in `library/memory/`.
- `module-selection`: the score matrix is optional (CHG-090 partly). `research.json` R-021 status corrected to a valid value. CHG-088 to CHG-090 opened (inverter type chosen by the harness, parameters proposed by the council, inputs without a source that stop a run).

- Questionnaire of the council (CHG-092): `core/questionnaire.py` records questions with the path of the input they fill, writes an offline HTML form in Spanish or English inside `projects/<project>/questionnaire/` (self-ignored), and `apply` checks and copies answers into the inputs, all or nothing. CLI `questionnaire add|build|apply|status`, 8 tests, `docs/questionnaire.md`. Real project: 7 site questions recorded.

- Backlog registered after the questionnaire: CHG-093 (derive cable data, do not ask), CHG-094 (agents emit questions), CHG-095 (optional inverter values), CHG-096 (full-power voltage window), CHG-097 (unverified council values), CHG-098 (library study unfinished), CHG-099 (zero-export rule), CHG-100 (open items of the real project). Work paused by the user.

- Growth of the harness (CHG-120 to CHG-127), from the consolidated recommendations: provenance of inputs (`core/provenance.py`, sidecar files, `critical_inputs` in manifests, declared by `module-fit`); maturity of modules (`maturity`, an open matter when not `production`); `shared/solar_geometry.py` replaces five copies of the sun direction and rule 19 is reworded; `modules --graph` (the order and the dependencies were already derived from `requires`/`publishes`); `knowledge/research/` with one file per theme and one numbering (`ResearchFolder`, `knowledge add --theme`); `DerivedCache` and the `derive` hook, used by `shading-wallace`; rules 18 and the new 23 of `CLAUDE.md` (delivery order is now 24). Suite: 764 tests, all pass, golden files unchanged. The `shading-wallace` tests that need the private project were skipped. Next: the recommendations for `discipline-expert`, `researcher` and `pv-works-expert`.

- Recommendations for the agents (CHG-128 to CHG-135): `docs/evidence.md` (flow, kinds of statement, confidence, statuses, order of sources, data never invented) and `docs/works-review.md` (constructability checklist, risk classes); `discipline-expert`, `researcher` and `pv-works-expert` rewritten with structural tests; `knowledge search --scope --status --theme`, `knowledge gaps`, `knowledge check` (equivalent questions by concepts or content words); optional `source_type`, `concepts`, `query` and `reviewed` in a result, a technical article cannot support `verified`; the notes of the works expert split in `knowledge/experts/works/`. The `build_parser` function was split to stay within the length rule.

- Recommendations for `brainstorm` (CHG-136 to CHG-145): `docs/council.md` (the council as a standard mechanism, roles, ten-criteria matrix, rounds, synthesis with traceability, tagged disagreements, alternatives, sensitivity); skill `brainstorm` and the three experts rewritten around it; `core/council.py` warns when a synthesis heading is missing or a disagreement is untagged (never blocks); `knowledge/council/` created empty. The council still recommends only: the user decides.

- Validation against pvlib (CHG-146 to CHG-152): `tools/validate_pvlib.py` compares an example hour by hour with pvlib (irradiation, shade between rows, incidence, cell temperature, energy); result in `docs/validation.md`. The thermal loss of `sizing-production` is now weighted by the hourly irradiance (it was 0.16 to 0.29 points below pvlib, now 0.02 to 0.09). Open: transposition model, clipping from variability, inverter curve, diffuse fraction, and the golden files, which need the reference project.

## 2026-12-08 (one language per simulation)
The simulation runs the pipeline once, in the language of the project, instead of twice. File and folder names were already neutral ASCII in the three repositories (checked on every tracked path); the wording of the templates keeps its correct grammar. Old simulations with both languages are still read. CHG-153.

## 2026-12-08 (ten sites against pvlib)
Ten invented projects at different sites and scales were run with real PVGIS data and compared with pvlib. Found and fixed: retired radiation database in the examples (CHG-154), inverter configurations that cannot be strung (CHG-155), the checking tool (CHG-157). Open: oversized inverter without a minimum DC/AC (CHG-156). FND-022. Another session now runs the ten projects through the coordinator and extends `arrangeable` for the string voltage window.

## 2026-12-08 Ten invented sites through pv-harness, modeler3d-harness and the coordinator
Done: CHG-158, CHG-159 (pv), CHG-036 to CHG-038 (modeler3d), CHG-007 and CHG-008 (coordinator). Annual energy against pvlib on the same irradiation: -3.4 % to +1.0 %. Open items: pv CHG-160 to CHG-164 and CHG-168 to CHG-172, modeler3d CHG-039 to CHG-041, coordinator CHG-009 and CHG-010. Uncommitted in the three repositories; nothing pushed.

## 2026-12-08: ownership, steps 1 and 2
Three commands let whoever coordinates avoid touching this harness's files: `import` (lists an envelope under this project's
own imports), `questionnaire apply --answers` (saves the given answers as this project's own, then applies them) and `show`
(project, questions, answers, requests, read-only JSON). Existing commands and outputs are unchanged.

## 2026-12-08: H-04, one place for the project paths
`Project` now builds every path used to read `project.json`, the inputs, their translations and the provenance and assets of a
project: new `document_file`, `read_document`, `inputs_file`, `translation_files` and `copy_inputs`. The sites that built those
paths by themselves now call them. Nothing else changed: same layout, same files, same output. `tests/unit/test_project_facade.py`
lists every line outside `core/project.py` that still builds such a path, with the reason it is not a read of project data.

## 2026-12-08: H-02, the layout decision lives in Project
Scaffold, the questionnaire and migration no longer decide where a project lives: `Project` answers (`has_visible_document`, `new_home`, `translation_file`, `pending_file`, `questionnaire_directory`). `home()` and the two layouts (hidden and in view) are unchanged, and no project was moved. `migration` only delegates the detection. The hidden folder itself (H-03) was not touched. `tests/unit/test_layout.py` fixes both layouts in every combination.

## 2026-12-08: the data of a project is written only through Project
The design loop, the questionnaire and scaffold no longer write project data themselves: `Project` has `write_document`, `write_inputs`, `write_translation`, `write_pending`, `record_decision`, `write_questionnaire` and `write_questionnaire_text`. Same layout, files and output. `tests/unit/test_project_writes_audit.py` lists every file that still writes, with the matrix row it belongs to; `test_project_writers.py` fixes the writers.

## 2026-12-08: permanent tests for the writes and the simulation snapshot
Two test files: `test_data_flows.py` runs the design loop (`pending`, `apply`, the history of decisions) and the creation of a project (`create`, `from_project`) on real projects, and `test_simulation_snapshot.py` runs a whole `simulate` on a project with no modules and checks the copy of the inputs and of the project file. Before them, line coverage showed that no executed test reached those lines in most harnesses. Tests only; no source changed.

## 2026-12-08: a new project with a declared installation runs
`new` lists every module and the run stopped on two modules that publish the same output for different mountings. `leave_out_conflicts` keeps the method that fits the declared installation (CHG-186). 4 new tests; suite 873 tests, 146 skipped.

## 2026-12-08: `missing` lists the empty inputs of a project
New read-only command (CHG-187). 2 new tests; suite 875 tests, 146 skipped.

## 2026-12-08: structure.posts is published when the project declares it
`design-basis.posts` (CHG-101, CHG-164): optional input with its source, validated, published as declared and sent by the `cad-bim` profile as optional. 6 new tests; suite 881 tests, 146 skipped.

## 2026-12-08: the electrical design is optional in the `cad-bim` profile
CHG-188. Handover of flat roof, pitched roof and ground byte-identical; carport and rural off-grid reach modeler3d; ground tracker still fails on its missing placements. 3 new tests; pv suite 884 tests (146 skipped), modeler3d 308, coordinator 97.

## 2026-12-08: `stow_direction` of a tracker
CHG-189 (partly): optional input `stow_direction` (east or west), validated, in the input schema and in `design-parameters.md`. No default, no deduction, no new output: the tracker still publishes no placements. 8 new tests.

## 2026-12-08: CHG-189 frozen
Partly, by decision of the user: no more tracker parameters until a real project needs a detailed tracker model; investigation closed.

## 2026-12-08: functional audit
`handoff` names the available profiles when the given one does not exist (CHG-190).

## 2026-12-08: functional audit, second pass
One message for a folder that is no project (CHG-191) and smoke tests of the commands that had none.

## 2026-12-08: functional audit, third pass
Smoke tests of simulate, new, import, schemas, council and migrate; three defects fixed; the behaviour of `schemas` is registered as open.

## 2026-12-08: functional audit, third pass
Smoke tests of simulate, new, import, schemas, council and migrate; three defects fixed; the behaviour of `schemas` is registered as open.

## 2026-12-08: functional audit, fourth pass
One message for a project that was never run; `show`, `questionnaire`, `handoff`, `export` and `migrate` exercised through the command line.

## 2026-12-08: functional audit, fifth pass
Five defects of the CLI fixed (library, knowledge import, council count) with tests; `library` speed registered as open.

## 2026-12-08: functional audit, sixth pass
Sweep with damaged files over every command; all tracebacks and internal messages found are fixed and covered by `test_cli_errors.py`. `cli.py` coverage of modeler3d and lv went from 58 % to 97 and 98 %.

## 2026-12-09: functional audit, seventh pass
The sweep with damaged inputs over seven pv examples ends with 0 tracebacks after three more fixes.

## 2026-12-09: one integrated electrical memo
The inverter selection, DC design, earthing and AC design memos become FV-MC-06 `electrical-design` (CHG-201): one template with markers, one sectioned input file, a general summary table of checks; values unchanged in the examples. Trackers keep no electrical memo until the DC part covers them (CHG-202).
FV-MC-06 then takes the structure of the integrated electrical memo given by the owner (CHG-204): equipment evaluation, consolidated equipment data and six parts. Short circuit and thermal check, selectivity, raceways, lightning risk, communications and the module comparison have no method yet: they render as open sections, rows marked open in the summary and open matters, and are recorded for research and implementation (CHG-205 to CHG-210).
FV-MC-06 recovers what the separate memos had and the new structure had dropped (purpose of the methodology, the export protection row) and adds figure 11, the use of each verified limit, drawn from the same checks as the summary table.

## 2026-12-09: one energy production and yield memo
FV-MC-09, FV-MC-05-S and FV-MC-05-F become FV-MC-09 `energy-yield` (CHG-211), built on a generic composite engine (`core/composite.py`) that FV-MC-06 now also uses. The template follows the yield assessment structure given by the owner, with markers only; the monthly resource, the IEC 61724-1 indicators and the row shading loss gain figures (the former plane and row memos had none). Seven aspects without a method are open sections and open matters (CHG-212). The plane losses defer to the shading study through `deferred` outputs (CHG-213). FV-MC-01 is unchanged. Examples give the same numbers in both languages.

## 2026-12-10: four memos for the client
A documents layer (`core/documents.py`) writes the memos from the markers kept by each module, so a memo can join
modules that run at different moments. The client receives FV-MC-01 solar resource and geometry, FV-MC-02 integrated
electrical design (with the module comparison), FV-MC-03 energy yield and FV-MC-04 structural (PV-CR in English);
the consolidated report and the compliance memo were removed (CHG-214, CHG-215). Open items in CHG-216 to CHG-220.
`migrate` now also merges the input files of the former electrical and production modules into their composite (CHG-203 done); a project with partial data still cannot run alone (CHG-221).

## 2026-12-10: FV-MC-01 completed with verified formulas
Köppen-Geiger classification, daily DNI, sun path chart and the basic wind speed added to FV-MC-01 from research read in primary texts (R-068, R-071, R-072); only the polar shading figure stays open (CHG-218). CHG-222 opened on figure references.

## 2026-12-10: FV-MC-02 short-circuit check
Third research round read in downloaded handbooks (R-082 to R-088). FV-MC-02 now calculates the breaking capacity and the thermal withstand of the feeder when the fault data are declared; selectivity, raceways, lightning and communications stay open (CHG-223).

## 2026-12-10: FV-MC-03 open topics closed
The low irradiance and bifacial PDFs saved by the researchers were read as text (R-091, R-092). FV-MC-03 now gives the monthly DC field energy next to the AC energy, the monthly wind speed from the solar study, the low irradiance loss fitted to the declared module efficiency with the PVGIS model, and the bifacial gain closed when the module is declared monofacial. The example has no open topic left in FV-MC-03; the Marion rear irradiance model stays in CHG-219.

## 2026-12-10: FV-MC-03 cascade and load balance
The loss table carries the energy left after each loss, from the reference energy to the delivered one; the DC-side losses come first so that E_dc is a step of the cascade. Optional monthly demand and 24 h load profile give the monthly coverage and the hourly self-consumption balance. Only the bifacial rear irradiance model stays open in CHG-219.

## 2026-12-10: FV-MC-04 wind on ground mounted arrays
New module `ground-wind` from the CIRSOC 102-2025 data already extracted in `knowledge/standards` (article 4.5.5, figures 4.5-9 to 4.5-11, Appendix B): velocity pressure in `shared/velocity_pressure.py`, scope limits, zones, static and dynamic force and moment coefficients, forces for a module, a support span and a row, strength combinations and support actions. The document layer gained conditional absent texts (`unless`). The example shows that its module does not withstand the zone 2 pressure (FND-024). CHG-217 keeps the profile, clamp, anchor, ballast and roof checks. The rail check (bending, shear, deflection) and the clamp tension were added as optional catalogue inputs.

## 2026-12-10: CHG-225 wind speed and foundation actions
FV-MC-01 quotes the basic wind speed from `wind-action` or from `ground-wind`: an absent marker may now carry `unless`, like an absent section. `ground-wind` reads the foundation tests that `site-loads-foundations` publishes (no cycle: the site loads study does not read the wind of the supports), derives the tension and the lateral action on one foundation from the declared posts per support and their spacing, and compares them zone by zone. On the ground, without declared global actions, `site-loads-foundations` leaves that comparison to the wind section; the ground example no longer declares the global actions, which the pipeline now derives (rule 22). In the example the foundations do not reach the action (24.3 kN against tests of 18 and 14 kN), consistent with FND-024.

## 2026-12-10: CHG-222 figure references follow the captions
A part of a memo numbers its figures on its own; its `FIG_*` markers, and any "Figure N" of its texts that quotes one of those numbers, are now tokens that `documents.renumber` resolves with the final number of the caption, so an optional figure or a part with figures before another no longer shifts a reference.

## 2026-12-10: CHG-224 an example runs the shading study
The shading method covers only an existing structure, so the carport could not run it: new example `existing-structure` (one row on a roof, two invented trees to the north), listed in `test_examples` and in `examples/README.md`. FV-MC-01 renders its shading part with the polar figure in both languages; the remaining gaps (wind-action, Wallace, aerial image wording) are CHG-226.

## 2026-12-10: CHG-114 hot resistivity of the DC strings
The DC drop used the declared resistivity as is, while the report stated a conductor temperature: the examples declared a hot value (0.0225) and the real project the value at 20 °C (0.0172), so the same input had two meanings. The input is now the copper resistivity at 20 °C, a hot value is refused, and the drop brings it to the conductor temperature with the constants already stored for the adiabatic check (R-082). Backlog rows CHG-096 and CHG-206 to CHG-210 were implemented earlier and are now marked done.

## 2026-12-10: CHG-150 part-load efficiency of the inverter
An optional declared curve replaces the single catalogue efficiency: the loss is weighted by the DC power of every hour of the mean days, after the thermal and DC-side losses, and FV-MC-03 states it beside the catalogue loss. The sources of the declared low irradiance and inverter curves may no longer be blank.

## 2026-12-10: delivery audit of FV-MC-01 to 03 (CHG-227), first fixes
The delivery auditor read the three memos of the ground example and answered NOT OK. Fixed first, the two critical findings: the DC strings were laid as one line of 204 modules (lengths up to 411 m and 16 mm2) and now run along their own row with the row pitch across; the export limit was applied to the whole AC output and now, with the declared 24 h load, acts on the export left after the load. Also the annual coverage, the open summary without topics and the profile against the monthly demand (the invented example data were inconsistent and are scaled). The rest of the list is in CHG-227.

## 2026-12-11: CHG-227 round 2, MC-02 audit items
One short-circuit level in the memo (the head breaking capacity is stated, the calculated total is compared with it and the summary row shows both); the export controller is an open matter only while its response time is not declared; on the ground the lightning structure is the array field of the layout (occupied length, rows by pitch, high edge height) and the example mounts at 0.6 m; the hot Vmp uses beta_Vmp = gamma_Pmax - alpha_Isc (R-093, secondary). Tests: 1098 OK.

## 2026-12-11: FV-MC-01 follows the reference memo, first slice
The user's reference memos (FV-MC-01 to 03 of a real project) are the target format for every PV project, with variants by clauses. First slice of FV-MC-01: table of the sun on the solstices and equinoxes (declination, noon altitude, sunrise and sunset in local time with the equation of time, day length), calculated by the pure `critical_dates`. Checked against the reference values. Tests: 1099 OK. Next: chapter order of FV-MC-01, then FV-MC-02 and FV-MC-03.

## 2026-12-12: leapfrog wiring of the DC strings
Optional `dc.cable.wiring: leapfrog` with the declared cable per module of each jump: both ends of a string stand at the inverter, so the circuit length is twice the run to the near end plus the jumps. FV-MC-02 explains the wiring (module turned 180°, manual check, cable of the module) only for that variant. Tests: 1103 OK.

## 2026-12-12: FV-MC-01 to 03 take the chapters of the reference memos
The three memo templates (es, en) now follow the chapter order of the reference memos: FV-MC-01 site, monthly resource, solar geometry, layout, horizon, uncertainty; FV-MC-02 standards, input data, equipment selection, DC engineering, AC engineering and coupling, short-circuit, raceways, earthing and communications; FV-MC-03 input data, first-year production, indicators and monthly balance, probabilistic scenarios. The general methodology of FV-MC-02 and FV-MC-03 moved to Annex D, the sections were not changed and no calculation changed. FV-MC-04 stays as it is (structural, other harness by the communication contract). Nothing is written to the reference projects. Both languages checked on the ground example.

## 2026-12-13: criteria from the review of a reference project (CHG-228)
Read-only review of a reference PV project (nothing written to it). Added: open matter for a TT arrangement bonded to
the supply earth, open matter for an AC drop with the resistance below the service temperature, bifacial gain of the DC
design and reverse currents. No golden file changed (the examples declare 90 °C and no bifacial gain). Open items
CHG-229 to CHG-234 (FND-025). Also fixed the tests and schema that the uncommitted feeder-ampacity work had left behind.

## 2026-12-14: delivery layout of a real job (CHG-235, US-026)
Read-only review of the reference job close to delivery (FND-026). New `core/editables.py`: with `editables` in the
project file each memo is written in `02_Editables/01_Calculos_y_Memorias/<folder>/` with assets, cover, index, the
client's Word template and the editor project; specification and lists go to `03_Pliego` and
`04_Computo_y_Cotizacion` (`kind` in manifests and documents). Heading numbers are removed when the template numbers
them, captions take the client's style and lose the duplicated alternative text, user edits of the cover are kept,
simulations never write there. New `issuing/` package and commands `layout` and `issue`: Word with pandoc and the
client's template (contents on their own page, bordered tables, centred figures, code in headers), PDF through Word,
drawings, quotation (Excel), reference documents, `Rev_<rev>_<date>` folders reused, draft refused unless
`--preliminary`. Memo folders renamed as in the reference (`01_Recurso_Solar`, `02_Calculo_Electrico`). Checked end
to end on a copy of an example with the client's template: five memos to Word and PDF. Open: CHG-236 to CHG-240.

## 2026-12-14: specification chapters, quotation quantities, cover wording (CHG-237 to CHG-240, US-027)
`ground-mounted` now runs the lists and the specification in Spanish and English (CHG-239); this showed that the
specification ignores the wind of `ground-wind` (FND-027, CHG-241). `editables.specification.chapters` splits the
specification into the chapter files of the client's tender template, keeps the client's and the user's chapters and
refuses a section left out (CHG-237); chapter links in subfolders are rebased at issue. Materials take an `item`
number (column in the table and CSV) and `issue` writes their quantities in the rows of the quotation sheet that name
them, through Excel, reporting changes, pending items and items missing from the sheet (CHG-238). Every memo, the
specification and the lists ship translated cover wording (CHG-240). Excel fill checked on this machine.

## 2026-12-14: CHG-242, the job folder given by the coordinator
`run --job` and `issue --job`: the coordinator says where the client's job is on every call (its US-021), the project
keeps nothing about it. Checked end to end through the coordinator on a copy of `ground-mounted`: tree, memos, Word and
PDF issued, nothing hidden in the job. Found and fixed: a deep job path (263 characters) made Word fail as "file not
found"; the issue now names the length. CHG-236 and CHG-241 paused by the user.

## 2026-12-14: golden reference delivery, FV-HD-01 and the wind of the specification (CHG-243, CHG-236, CHG-241)
The closed reference job was copied, read only, to the coordinator's private project as the golden delivery and
compared chapter by chapter with the harness (FND-028). It settles the two paused items: new module
`structural-handover` issues FV-HD-01 for the structural engineer and replaces FV-MC-04 (`replaced_by` in the document);
the specification states where its wind loads come from. Open differences: CHG-244 to CHG-247. Tests: 1168 OK.

## 2026-12-14: reference project brought up to date (CHG-246)
`missing` reported every filled list of numbers as empty (110 values, 23 really empty): fixed. `migrate --wording` fills
the blank wording of an old project from the example without touching a value; done on the reference project, which now
stops at 13 inputs only the owner can give (listed in CHG-246). Adding the schema keys blank was tried and dropped: the
schema joins every installation and blank optional keys break complete projects. Tests: 1171 OK.

## 2026-12-15: owner decisions CHG-244 and CHG-249
The memos keep their annexes and the issue adds the equipment datasheets as an annex of the memos. Cables declared in
direct sunlight (DC strings, AC feeder) carry the 0.85 of AEA 90364-7-771, 771.16.2.3.2, read from the stored standard
and stated in the memo. Tests added: `test_sun_factor`, datasheet annex in `test_editables`.

## 2026-12-15: reference project against the golden delivery
CHG-246 and CHG-250 closed, CHG-251 done, CHG-252 opened, FND-030. Optional meter, standard transformers to 600 A in the
examples, grouping arrangement of the feeder, strings per MPPT chosen by the design.


## 2026-12-15: study of AEA 90364-7-771
Every table of the standard read from the page images and verified: 50 table files in
`knowledge/standards/aea-90364-7-771/`, pending review by a licensed professional. The 0.95 factor for flexible
conductors and the symmetry factor of cables in parallel are located. A library document can be kept as a reference
outside the study (`library reference`); IEC 60617 is one, as a symbol catalogue.

## 2026-12-15: differences with the golden delivery
CHG-252, CHG-247 and CHG-244 (second part) closed: section of each string, longer strings shared among the inverters,
bypass groups with fuses and switch, raceway fill from the DC strings and the inverters, board outside the scope, counts
in words and the "Donde:" list after every formula. CHG-245 closed with the civil drawings of 291-dwg-module. FND-031
(golden drops of the shorter strings) and FND-032 (tilt 45° of the golden) recorded.

## 2026-12-15: commissioning protocol (CHG-254)

- New module `commissioning` (FV-PM-01, PV-COM-01): test sequence of IEC 62446-1 category 1, expected Voc and Isc per string with tolerance bands and blank measurement columns, insulation test voltage and minimum resistance selected by the system voltage (`dc.voc_cold_max` or a factor of the STC string Voc). Reference conditions, tolerances and the test table are inputs with their source.
- Ground-mounted example runs it in both languages; checked by hand: S1 670.2 V and 11.14 A at 800 W/m2 and 45 C; 773.6 V selects the 1000 V row.
- 1225 tests OK.

## 2026-12-15: operation and maintenance manual (CHG-255)

- New module `operation-maintenance` (FV-OM-01, PV-OM-01): operation sequence, preventive maintenance plan with yearly hours, spare parts from the design counts. Checked by hand on the ground-mounted example: 39.5 h a year; 3 modules (2.04 rounded up) and 4 connector pairs (minimum).
- 1229 tests OK.

## 2026-12-15: grid connection study (CHG-253)

- New module `grid-connection` (FV-MC-05, PV-CR-05). Ground-mounted example checked by hand: Sk 3.118 MVA, R = X = 0.0363 ohm, rise 0.91 % at the 40 kW export limit, SCR 39. Outputs use the `connection.` family, since `grid.` belongs to the design basis.
- 1234 tests OK.

## 2026-12-15: bifacial gain (CHG-256)

- First estimate of the rear-face gain in the production (FV-MC-03), with the user's agreement to change production results. Checked by hand on the ground-mounted example: coverage 0.58, gain 6.22 % (about 6.3 % by hand). No golden file changed: they come from the private reference project, which is monofacial and not present here.
- 1239 tests OK.

## 2026-12-15: capacity test and monitoring (CHG-257)

- New module `capacity-test` (FV-PM-02, PV-COM-02). Ground-mounted example checked by hand: cell 48.0 C, DC 66.7 kW, AC 64.3 kW, acceptance 62.4 kW at 800 W/m2 and 25 C.
- 1243 tests OK.

## 2026-12-15: grid-connected storage (CHG-260)

- New module `storage-dispatch` (FV-MC-15, PV-CR-15). Ground-mounted example (100 kWh, 50 kW, 90 %): balance closes (158 254 kWh = 104 276 direct + 35 119 charged + 18 859 exported), losses 10 % of the charge, 316 cycles; self-consumption 65.9 % to 88.1 %. Outputs use the `dispatch.` family, since `storage.` belongs to the off-grid storage module.
- 1247 tests OK.

## 2026-12-16: snow, spectral and LeTID losses (CHG-263)

- Declared with their source, they enter the DC side of the FV-MC-03 cascade and are said in the memo only when
  declared. The ground-mounted example declares LeTID 0.5 % and spectral 0.4 %.
- Lender model FV-MC-16 (CHG-264): the debt service follows the cash flow of each year so that it meets the P50 and P90
  coverage targets; the gearing caps the debt. `economic-evaluation` now publishes `economics.money`. The ground-mounted
  example declares fictitious money and debt terms; its economic memo is evaluated too.
- Hourly cable losses (CHG-262): optional `cable_losses: hourly`; in the ground-mounted example the DC cable loss falls
  from 0.49 % to 0.29 % and the AC one from 0.55 % to 0.38 %. Without the option nothing changes.
- Equipment, certificate and warranty register FV-PM-03 (CHG-265): one row per module in the order of its string and
  one per inverter, with the serial number left to fill at reception.
- Inspection and test plan FV-PM-04 and decommissioning plan FV-OM-02 (CHG-266). In the ground-mounted example 14 hold
  points; 4,714 kg removed, 85 % recovered.
- Carbon footprint FV-MC-17 (CHG-268): in the ground-mounted example 60.3 t CO2e embodied, 16.1 g/kWh, payback in
  1.0 years. The yield now publishes `emissions.grid_factor`.
- Geotechnical survey received as a data block of the loads and foundations study (CHG-271).
- Glint and glare study FV-MC-18 (CHG-267): in the ground-mounted example only the west road gets the reflection,
  690 minutes a year at sunrise around the equinoxes.
- Trackers that follow the ground (CHG-270): blocks with their own slopes, checked against the admissible ones, in
  the ground-tracker example.
- Complete PV input form with N/A answers (CHG-272).
- Reproduction of a real job through the coordinator: link rebase fixed at issue (CHG-273); file name of the lists left open (CHG-274).
