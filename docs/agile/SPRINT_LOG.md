# Sprint log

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
