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
| US-007 | E3 | Technical specification for tendering | deliverable | `technical_specification` | 1 | done |
| US-008 | E1 | Implantation areas defined by the user, automatic or manual, with exclusions | projects can be described | `array_layout`, `dc_design` | 1 | done |
| US-009 | E2 | Blank project command | new projects can start | `core/scaffold.py` | 1 | done |
| US-010 | E3 | Clause library with options for the specification | less wording per project | `technical_specification` | 2 | done |
| US-011 | E4 | Optional studies | a project runs only what it needs | engine, manifests | 2 | done |
| US-012 | E2 | Issue state computed from open matters | no draft passes as final | engine | 2 | done |
| US-013 | E2 | Council of three low-cost experts that debate and propose a solution | decisions with alternatives | `.claude`, `knowledge/experts` | 1 | done |
| US-014 | E3 | Numbered simulations shaped as the user receives them, internal files hidden | progress can be measured | `core/simulation.py` | 1 | done |
| US-015 | E1 | Off-grid and hybrid systems: demand, batteries, autonomy, generator and monthly balance | new system types | `energy_storage`, engine | 1 | done |
| US-016 | E2 | Private library of standards and documents with a study record and private memory | experts learn from official sources | `knowledge/library.py`, `.claude` | 1 | done |
| CHG-001 | E1 | The azimuth figure of the solar memo is drawn by the harness from the azimuth of the project (it was a hand-annotated photo); the project site image is optional (`project.site_image`) | wrong figure in a report | private project assets | 1 | done |
| CHG-002 | E1 | The sequence diagram of the solar memo is drawn by the harness in Spanish and English (it was a Spanish image) | English report shows Spanish | private project assets | 3 | done |
| CHG-003 | E1 | Annex figure descriptions are file-like and lack accents | readability | module templates | 2 | done |
| CHG-004 | E1 | English translation not reviewed by a person | risk of wording errors | `template.en.md`, translations | 2 | open |
| CHG-005 | E1 | AC, inverter and production reports choose connection wording from the installation, and AC, inverter and DC their standards; compliance, consolidated report, wind, resource and shading templates still assume one installation | the harness is not reusable as is; layout and specification are done | module templates | 1 | in progress |
| CHG-013 | E1 | The layout describes one rectangular structure with equal rows; several areas or free module positions cannot be defined | many projects cannot be described | `array_layout`, `shared/geometry.py` | 1 | done |
| CHG-006 | E1 | Economic report reference checked against the document (R-012) | traceability | `economic_evaluation` | 2 | done |
| CHG-007 | E4 | Most tests are skipped without a private project | weak checks on a clean clone | `tests` | 2 | open |
| CHG-008 | E1 | Shading and DC studies use the layout positions when the user defines the areas | cable lengths and shade per module are estimates | `shading`, `dc_design` | 2 | done |
| CHG-009 | E3 | The reports still draw a simplified single-line figure; decide whether the drawing harness replaces it | overlap with the drawing harness | `shared/single_line.py` | 3 | open |
| CHG-010 | E3 | The quotation spreadsheet of the owner is not filled: its blank form was not found; lists are Markdown and CSV | manual transfer | `equipment_lists` | 3 | blocked |
| CHG-011 | E4 | The pipeline reports inputs that do not match their schema, by name | bad structure is reported only by the parameter classes | `core/pipeline.py` | 3 | done |
| CHG-012 | E1 | AC design keeps open a declared earth requirement stricter than the electrical limit; printing it in the memos, breaking capacity and device type need template changes | memos and specification may differ | `ac_design`, `regulatory_compliance` | 1 | in progress |
| CHG-014 | E1 | The layout plan and shading positions follow user areas; row shading of the Wallace study, wind zones, quantities by structure length and the DC figures ignore them; those documents stay open | wrong results if relied on for multi-area sites | `shading`, `wind_action`, `equipment_lists`, figures of `array_layout` and `dc_design` | 1 | in progress |
| CHG-015 | E2 | A project of another installation can start from an example (`new --from examples/<name>`); there is still no neutral wording for every module, wind and documents included | heavy start for a new user | module inputs | 2 | in progress |
| CHG-016 | E1 | Off-grid and hybrid have a preliminary battery circuit (currents, protection, conductor); bank short circuit, controller voltage window, equipment compatibility, lists and specification are missing | preliminary sizing only | `energy_storage`, electrical modules | 1 | in progress |
| CHG-017 | E1 | Energy balance is a monthly average, without hourly simulation or runs of cloudy days | autonomy rests on an assumption | `energy_storage` | 2 | open |
| CHG-018 | E2 | Knowledge of the experts is empty until research is requested | proposals rest on model judgement | `knowledge/experts` | 2 | open |
| CHG-019 | E1 | The wind module implements the current edition of the wind code (US-020) | | `wind_action` | 1 | done |
| CHG-020 | E2 | Calculation record keys and figure file names are English; a tool that read the Spanish keys of a published record must be updated | against the English harness rule | module figures, templates, records | 1 | done |
| CHG-021 | E2 | A Poppler based page renderer exists beside the Windows one; it was not run on another system | other systems cannot read tables from images | `tools/render_pdf_pages.ps1` | 3 | in progress |
| US-017 | E2 | Data of standards as English JSON with file and page, searchable and checked | values usable in brainstorms and later in modules | `knowledge/standards`, `knowledge/standards.py` | 1 | done |
| US-018 | E2 | Documents are studied by two Haiku readers and checked and corrected by two Sonnet verifiers | extracted data is not stored unchecked | `.claude/agents/study`, `.claude/skills/study-library` | 1 | done |
| US-019 | E2 | The debate of the solution council is a stage of every simulation, decided by the user | designs are not closed without a decision | `core/council.py`, `core/simulation.py`, `.claude/skills/simulate` | 1 | done |
| US-020 | E1 | Wind action follows the current edition of the wind code | outdated design loads | `wind_action` | 1 | done |
| US-021 | E1 | A project describes its installation and a module without a method for it is not calculated | one installation's method applied to another | `core/installation.py`, manifests | 1 | done |
| US-022 | E1 | Invented example projects state what is supported for each kind of installation | the harness is only proven on one project | `examples/`, `tests` | 1 | done |
| US-023 | E1 | Surfaces with their own plane, and rows spaced apart on horizontal surfaces | no layout for flat roofs, ground or roofs of several slopes | `shared/row_spacing.py`, `shared/geometry.py`, `shared/implantation.py` | 1 | done |
| US-024 | E1 | Single phase electrical design, and the shade between spaced rows stated | residential and row installations had no figure | `ac_design`, `inverter_selection`, `shared/row_shading.py` | 1 | done |
| CHG-022 | E2 | Some tables of the studied wind code are not extracted (listed under `pending` in its `standard.json`) | those cases must be read in the document | `knowledge/standards/cirsoc-102-25` | 2 | done |
| CHG-023 | E2 | The transcriptions of the studied wind code had one review by agents (no wrong grid value found; notes and missing rows corrected) but no review by a professional; curve readings are approximate and the standard has apparent misprints and inconsistencies, recorded in the notes of each table | a wrong value could reach a design | `knowledge/standards/cirsoc-102-25` | 1 | open |
| CHG-024 | E1 | The consolidated report and the specification cite the current wind edition and give strength and service wind loads | | `consolidated_report`, `technical_specification` | 1 | done |
| CHG-025 | E1 | The free roof figures do not cover the height ratio of a narrow raised row; the wind study stays a draft until a professional accepts the analogy or a specific study exists | wind pressures not covered by the code | `wind_action` | 1 | open |
| CHG-026 | E2 | The council brief carries only numeric results, so experts miss text results such as module orientation and the type of a load | weaker debate | `core/council.py` | 2 | done |
| CHG-027 | E2 | A demand carrying a check on a published number is assessed by the engine in the next brief; other demands remain for the debate | exigency is not checked by code | `core/council.py`, modules | 1 | done |
| CHG-028 | E1 | Selection and layout place coplanar rows only; flat roofs and ground need row spacing, tilted surfaces of several orientations need surfaces instead of one structure (with CHG-014) | no layout for flat roofs or ground | `shared/geometry.py`, `array_layout`, `module_selection`, `shading` | 1 | done |
| CHG-029 | E1 | Electrical design covers low voltage and string inverters only | no medium voltage, micro, optimizer or central designs | `ac_design`, `dc_design`, `inverter_selection`, `equipment_lists` | 1 | open |
| CHG-030 | E1 | Ground, flat roof and pitched roof examples reach production and economics; no example runs the wind study or the document modules, which need a wind method | their behaviour for other installations is untested | `examples/` | 1 | blocked |
| CHG-031 | E1 | AC and inverter reports keep a standards set per country with a generic IEC fallback; decision of the user: wording is only Spanish and English and the country is just the place of the project, so those sets are to be replaced by one generic wording (the solar memo is done) | reports for other countries need rewriting (with CHG-005) | templates, `regulatory_compliance` | 2 | in progress |
| CHG-032 | E2 | A blank project does not ask for the installation description | it must be added by hand | `core/scaffold.py` | 2 | done |
| CHG-033 | E2 | Successive simulations tighten the demands on one project only; each level should also exercise another kind of installation | generality is not exercised | `.claude/skills/simulate` | 2 | done |
| CHG-034 | E1 | Production deducts other planes month by month and DC keeps the design open; string assignment, hourly mismatch, shade and wind per plane are missing | multi-slope designs stay drafts | `solar_resource`, `sizing_production`, `dc_design` | 1 | in progress |
| CHG-035 | E2 | The layout report states row pitch, spacing rule and the plane of each surface; module selection does not | reports omit how rows were spaced | `module_selection`, `array_layout` templates | 2 | done |
| CHG-036 | E2 | Row spacing assumes a horizontal surface and one module per row in depth; only direct shade is estimated | tables of several modules, slopes and annual row shading missing | `shared/row_spacing.py`, `shading` | 2 | open |
| CHG-037 | E1 | AC and inverter templates and the single-line diagram assume three phase, hybrid and zero export (needs approval to edit templates) | single phase reports show three phase formulas | `ac_design`, `inverter_selection`, `shared/single_line.py` | 1 | done |
| CHG-038 | E1 | Shading between rows has its own report and production deducts it when it runs; no example reaches production because incidence loss has no method for row installations | row installations lack a shading report | `shading`, `sizing_production` | 1 | done |
| CHG-039 | E1 | Wind on rooftop and ground panels has extracted data but no method nor document (needs a new template) | no wind loads for those installations | `wind_action`, `knowledge/standards` | 1 | open |
| CHG-040 | E1 | Reference data brought from another harness (uncertainty, monthly temperatures, string cable, DC protection, bonding, equipment families) sits in the private library, pending review and unused | none until reviewed | `library/memory`, `sizing_production`, `dc_design` | 2 | open |
| CHG-041 | E1 | P90 stays an open matter until the source of the yearly irradiance variability is declared; justifying the value is a task of each project | P90 may be optimistic | `sizing_production` inputs | 1 | done |
| CHG-042 | E1 | Short circuit is bounded from declared transformers and supply cable on an unlimited network; phases other than three and motor contribution are not calculated | breaking capacities unverified | `ac_design` | 1 | done |
| CHG-043 | E1 | The load supply voltage range is not checked against the site voltage | a mismatch would pass unnoticed | `inverter_selection`, `ac_design` | 3 | done |
| CHG-044 | E1 | AC and inverter reports and the single-line figure follow zero export, export or hybrid | reports of other connections must be reviewed | `ac_design`, `inverter_selection` | 1 | done |
| CHG-045 | E1 | Incidence loss has a method for any fixed plane (`site-losses`); a pitched roof reaches production. Obstacle shade is only taken as a declared value | most installations stop at the electrical design (blocks CHG-030) | `shading`, `sizing_production` | 1 | done |
| CHG-046 | E4 | Input schemas fit every example and the reference project; they are checked with warnings, so an optional value still listed as required rejects nothing | validation would reject valid projects | `schemas`, `core/schema.py` | 3 | done |
| CHG-047 | E1 | The consolidated report no longer needs the obstacle range; its wording and the wind results it needs still assume the existing structure | they cannot run where the plane losses module is used | `consolidated_report`, `site_losses` | 1 | done |
| CHG-048 | E1 | AC report wording and open matters follow TT, TN or IT; the fault protection of TN and IT is not calculated and other modules still quote the TT earth resistance | a TN or IT project would get wrong wording and criterion | `ac_design` | 1 | done |
| CHG-049 | E1 | The new export, hybrid and generic standards wording is a draft not reviewed by an engineer | wording may omit requirements | `ac_design`, `inverter_selection` | 1 | open |
| CHG-050 | E1 | Fault loop impedance (TN) and first and second fault (IT) are not calculated; those projects get no compliance, consolidated report or specification | those projects stay open | `ac_design`, `regulatory_compliance`, `technical_specification` | 1 | open |
| CHG-051 | E1 | Audit: TN-C receives a residual current device and a four-pole breaker that would switch the PEN | wrong or misleading results | `ac_design` | 1 | done |
| CHG-052 | E1 | Audit: the metering transformer is sized from the load only, also when the plant exports | wrong or misleading results | `ac_design` | 1 | done |
| CHG-053 | E1 | Audit: the surface plane loss is one yearly factor applied to every month and counted inside the performance ratio | wrong or misleading results | `surface_planes`, `sizing_production` | 1 | done |
| CHG-054 | E1 | Audit: row shading studies only the first area and treats contiguous module positions as spaced rows | wrong or misleading results | `row_shading` | 1 | done |
| CHG-055 | E1 | Audit: obstacle shade not evaluated is silent in production and published as an input of zero | wrong or misleading results | `site_losses`, `sizing_production` | 1 | done |
| CHG-056 | E1 | Audit: export reports still draw a battery and relay texts | wrong or misleading results | `shared/single_line.py`, `examples` | 1 | done |
| CHG-057 | E1 | Audit: shading no longer opens a matter for user areas although its wording assumes one row and plane | wrong or misleading results | `shading` | 1 | done |
| CHG-058 | E1 | Audit: the battery circuit adopts a failing conductor and ignores the surge of the loads | wrong or misleading results | `battery_circuit` | 1 | done |
| CHG-059 | E1 | Audit: the fault current bound has no voltage factor nor impedance tolerance, so it is not an upper bound | wrong or misleading results | `ac_design` | 1 | done |
| CHG-060 | E1 | Audit: hybrid wording assumes export; template sentences and solar source wording are false for some installations | wrong or misleading results | `inverter_selection`, `sizing_production`, `ac_design`, `dc_design`, `solar_resource` | 2 | done |
| CHG-061 | E1 | Audit: specification and results still carry the TT earth limit on TN and IT | wrong or misleading results | `technical_specification`, `ac_design` | 2 | done |
| CHG-062 | E1 | Audit: unclamped incidence modifier, doubled minus sign on a gain in the loss chart, a broken example phrase | wrong or misleading results | `shared/incidence.py`, `sizing_production`, `examples` | 3 | done |
| CHG-063 | E1 | TN and IT projects get no compliance, consolidated or specification documents; user areas keep the shading study open (the solar memo is now generic: no wording by installation or country) | documents missing or open | several modules | 2 | open |
| CHG-064 | E3 | Invented data is marked in the exchange file and never handed over; the single-line sequence texts of the inputs are not chosen by earthing family | another harness may take example values as results | `contracts`, `core/handover.py`, module inputs | 2 | in progress |
| CHG-065 | E1 | The implantation report presents the reference structure and the defined areas as two adopted layouts, and published lengths of the reference structure sit beside the totals of the areas | a reader may take the wrong module count or length | `modules/array_layout` | 2 | open |
| CHG-066 | E2 | Stored article numbers of one wind standard read from its index disagree with those of the extracted text | a proposal may cite the wrong article | `knowledge/experts`, `knowledge/standards` | 2 | open |
| CHG-067 | E1 | Inverter comparison kept configurations that remove modules the inverters could take and adopted an oversized one without saying so; configurations still come from the inputs, not from the generator | misleading options when the array changes | `modules/inverter_selection` | 2 | done |
| CHG-068 | E2 | In the tropics (latitude within the maximum declination) and at latitude 0 the azimuth facing the equator is arbitrary, yet it is the baseline of the azimuth effect and of the closed-form check | the effect against the equator-facing azimuth can mislead; the baseline should be the best swept azimuth there | `solar_resource` | 2 | open |
| CHG-069 | E3 | Record keys of the solar study still say `azimuth_0` or `north` while the value is that of the plane facing the equator; the polar belt is excluded only by the latitude limit of 66 degrees, not derived from the declination; the PVGIS request fixes `loss` and `peakpower`; the hourly helpers of `shared/` use a fixed 15 degree step | names that mislead, a limit that cannot be raised safely | `solar_resource`, `shared/hourly.py`, `shared/incidence.py` | 3 | open |
| CHG-070 | E3 | Module selection still assumes the two orientations Portrait and Landscape in its wording and a fixed ranking tie order; the cold Voc margin is a flat percentage, not the thermal-voltage form; the `n1500`/`n1000` aliases stay for FV-MC-06/07 | other mounting systems (trackers, vertical) and a finer Voc model are not covered | `module_selection`, `dc_design`, `inverter_selection` | 3 | open |
| CHG-071 | E2 | Trackers: the geometry, the irradiation on the moving plane and the inverter study follow the rotation; DC and AC design, incidence loss of the moving plane (site losses excludes trackers), residual diffuse shade, production, economics and wind still assume fixed surfaces or need the layout frame | a tracker project stops after the inverter study | `dc_design`, `ac_design`, `site_losses`, `sizing_production`, `wind_action` | 2 | open |
| CHG-072 | E3 | Tracker geometry: vertical-axis and dual-axis trackers have no verified spacing criterion (R-017); tilted axis and cross-axis slope are read from the inputs, not derived from a slope azimuth | limited to single-axis trackers | `tracker_geometry` | 3 | open |
| CHG-073 | E3 | Mountings of research R-015 (vertical bifacial east-west, low-tilt east-west roof, floating, agrivoltaic, roof-integrated) have no identifier in the installation vocabulary and no example; only the thermal set exists for `ground`, `flat-roof`, `carport`, `tracker`, `pitched-roof`, `facade`; `existing-structure` and `floating` need an explicit set | the harness cannot claim those installations | `core/installation.py`, `shared/thermal_sets.json`, `examples/` | 3 | open |
