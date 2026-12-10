# Architecture

```
project (data) ──► Pipeline ──► Module plugin ──► report.md / results.json / assets
                      │              │
                   Registry      outputs() ──► Envelope ──► outputs.json ──► exchange.json ──► other harnesses
                      ▲                                          ▲
                manifest.json                          imports from other disciplines
```

## Layers (dependencies point inwards)
| Layer | May depend on |
|---|---|
| `domain` (pure model) | standard library, numpy |
| `parameters`, `presenter`, `record` | domain, core helpers |
| `module` (facade) | the layers above, contracts |
| `shared` (domain knowledge used by several modules) | standard library |
| `core`, `contracts`, `knowledge`, `shared` | never on a concrete module |

Modules never import each other: they exchange data only through published outputs.

## Shared packages
| Module | Content |
|---|---|
| `shared/orientation.py` | mounting orientations |
| `shared/catalogue.py` | catalogue of candidate modules: validated by `module-fit`, rebuilt from `catalogue.modules` by the studies that read it |
| `shared/geometry.py` | layout of one orientation on a structure; `layout_from` rebuilds it from the values `module-fit` publishes as `fit.modules` |
| `shared/strings.py` | distribution of modules in strings and inverter inputs |
| `shared/solar_geometry.py` | declination and the sun direction (east, north, up); `tracker-geometry`, `shading`, `shading-wallace` and row spacing read it, none keeps its own copy |
| `shared/hourly.py` | hourly irradiance on a plane for the mean day |
| `shared/diagrams.py`, `charts.py` | drawing helpers and charts used by several reports |
| `shared/single_line.py` | simplified single-line diagram |

## Design patterns in use
| Pattern | Where | Why |
|---|---|---|
| Plugin + Registry | `core/registry.py`, `manifest.json` | add modules without touching the engine |
| Template Method | `core/pipeline.py` driving `core/module.py` | one execution sequence for all modules |
| Strategy | `shared/orientation.py` | new mounting orientations |
| Specification | `module_selection/domain.py` (`Rule`) | admissibility rules as data |
| Repository | `knowledge/repository.py` | one access point to the research file |
| Adapter | `*/record.py` | keep the legacy result keys without polluting the domain |
| Presenter | `*/presenter.py` | formatting separated from calculation |
| Dependency Injection | `Pipeline(project, registry, build_directory)` | testability |

## SOLID
- **S**: parameters, domain, presenter, record and figures are separate files.
- **O**: new modules, orientations and rules are added, not edited in.
- **L**: every `Module` is interchangeable for the pipeline.
- **I**: optional behaviour (`figures`, `warnings`) has defaults.
- **D**: the engine depends on the `Module` abstraction.

## Languages
Spanish is the default. `--lang en` overlays `inputs/i18n/en/<module>.json` on the inputs, renders
`template.en.md`, switches the number convention (`core/language.py`) and builds into `.pvharness/build/en/`. Documents are
published to an `en/` folder beside the Spanish ones; records are not republished. A translation may replace text
only, never a value (`core/localization.py`). Both templates of a module must use the same markers. Translated
static files go in `assets/i18n/en/<module>/`. When a Spanish template or wording changes, its translation must
be updated too: only the marker set is checked automatically.

## Handover to other harnesses
`core/handover.py` selects the outputs named in a profile of `handoffs/` into one envelope. See `docs/handover.md`.

## Clauses, optional inputs and issue state
`core/clauses.py` and `core/clause_library.py` fill project wording. A manifest may list `optional` outputs, used when
present. Modules report `blockers`; the pipeline writes `.pvharness/build/status.json`.

## Design feedback
A module may return `Proposal(module, path, value, reason)`. The pipeline writes the value into the inputs where it
is defined, records it in `projects/<p>/decisions.json`, and runs the **whole** pipeline again until nothing else
is asked (maximum 5 passes; oscillations and conflicting requests are errors). No built-in module proposes
changes yet: the wind study is the first candidate.

## External data
`Module.acquire` is the only step that may reach outside, through a cached, injectable source
(`core/services.py`). Solar data is requested from PVGIS whenever the site or the plane changes. Only coordinates,
angles and database name are sent. `--offline` uses the cache only.

## Execution
1. Load `project.json`; discover manifests.
2. Order modules from `requires` / `publishes`; imported envelopes can satisfy requirements. A module depends on
   whoever publishes what it requires: nothing else is declared. `python harness.py modules --graph` shows the order.
3. For each: parse, compute, publish, render, write.
4. Compare with the previous envelope and list changed outputs.
5. Write `.pvharness/build/exchange.json`.

## Research knowledge
`knowledge/research/` holds the research already done, one file per theme (`cables`, `wind-and-cfd`, `trackers`,
`equipment`, `general`) with a single numbering `R-NNN` across them (`ResearchFolder` in `knowledge/repository.py`).
`harness.py knowledge search|list|add|import` read every theme; `add --theme <name>` chooses the file, `general` when
none. A question answered in any theme is answered, and a failed search is recorded like any other result.
`search` filters by `--scope` (research, experts, all), `--status` and `--theme`; `knowledge gaps` lists the questions
still `not_found`. The notes of an expert are a file or, like `experts/works/`, a folder with one file per theme and one numbering; every
command reads both. `knowledge check` finds an equivalent question by its declared concepts or by its content words. The meaning of the
statuses, the kinds of source and the kinds of statement is in `docs/evidence.md`.

## Derived results
`core/derived_cache.py` keeps, under `.pvharness/cache/derived/`, results that depend only on declared inputs and can
always be regenerated. The file name carries a fingerprint of the inputs and of the harness code, so a change of either
calculates again and deletes the stale file; a damaged file is calculated again. A module uses it only in `derive`
(after `acquire`, before `compute`), which keeps the calculation pure. `shading-wallace` caches its sky cells. The
result of a whole module is already reused by its fingerprint (see the incremental pipeline).

## Methods and memos
Engineering methods are common code in `shared/` and are tested once; a memo (module) chooses which to use, interprets
the result, writes the report and sets its acceptance criteria. Decisions, conclusions, selections and wording are never
shared between modules. A simulation is the complete, reproducible run of the harness: nothing in it is edited by hand
and any correction runs the whole pipeline again.

## Provenance and maturity of modules
An input keeps its plain value; where it comes from is written beside it in `.pvharness/inputs/provenance/<module>.json`
(`core/provenance.py`): `source` (datasheet, standard, survey, measurement, regulation, user-choice,
fictitious-example), and `document` and `page` when the source is a document. A manifest lists its `critical_inputs`
(`*` stands for every item of a list); a critical input without a valid origin is an open matter, so the documents stay
in draft. The origin is part of the fingerprint. A manifest may declare `maturity` (`draft`, `validated`, `production`);
only `production` modules may take part in a delivery, and a manifest without the key counts as production.

## The council
A standard mechanism for relevant decisions, described in `docs/council.md`. `core/council.py` records the proposal and the decision of the user per simulation and warns (never blocks) when the synthesis lacks a heading or a disagreement is not tagged. The council recommends; it never changes a project. Generic lessons live in `knowledge/council/`.

## Incremental pipeline
A module is recalculated only when its fingerprint changes. The fingerprint covers: the code of the harness, the
module directory (also plugins outside `src/pvharness`), the module input schema, the inputs, the values it requires
or reads optionally, the template, the language, the project settings, the installation, the static assets and, for
modules that ignore user-defined areas, `layout.frame.user_defined`. Before a recalculation the build folder of the
module is cleared; a publish removes only the assets that the harness itself published earlier and that the new build
no longer has (tracked in `.pvharness/published/`). The PVGIS cache is not covered: a refreshed or deleted cache does
not recalculate anything, use `--all` to force it.

## One question per module: layout and electrical design
- The layout owns where the inverters stand: `array-layout` takes the optional input `inverter_position` (in the layout
  frame, validated by `shared/inverter_position.py`) and publishes `layout.inverter_position`; the DC part of
  `electrical-design` reads it (optional) for the DC cable length. Its own `inverter_position` input remains only as a
  fallback for projects that predate the layout value. Tracker fields do not publish it (the DC part does not cover
  trackers).

## Integrated electrical design (FV-MC-02)
- One module, `electrical-design`, issues one memo (delivery `06_Diseno_Electrico_Integral` /
  `06_Electrical_Design`) in four parts, each a sub-package with its own parameters, domain, presenter and record:
  `inverter` (comparison and selection), `dc` (strings, cables, protections), `earthing` (arrangement, residual current
  devices, earth resistance) and `ac` (feeders, breakers, metering). The facade (`module.py`) runs them in that order
  and each part reads what the earlier ones publish, so the numbers are those of the former separate memos.
- The inputs are one file with a section per part (`inverter`, `dc`, `earthing`, `ac`); the schema and the English
  overlay follow the same sections. The markers of a part carry its prefix (`INV_`, `DC_`, `PE_`, `AC_`) and the
  clauses of `installation.<language>.json` theirs (`CLAUSE_INV_...`); `CLAUSE_ED_...` and `SUMMARY_...` belong to the
  memo as a whole. `presenter.py` builds the general summary table of checks and its verdict.
- The memo reads: equipment evaluation and selection, consolidated data of the selected equipment, Part I DC, Part II
  AC and coupling, Part III short circuit and selectivity, Part IV raceways, Part V earthing and lightning, Part VI
  communications and export control. A section whose method the harness does not have yet is listed in
  `presenter.OPEN`: its `OPEN_...` marker says it is open, it is a summary row marked open and an open matter, so the
  memo is not issued while it stays open (CHG-204 to CHG-210).
- The earth resistance limit (`earthing.max_resistance`) exists for TT only. The method covers string inverters, low
  voltage, one or three phases and every fixed mounting; trackers are not covered (CHG-202).

## Composite memos and energy yield (FV-MC-03)
- `core/composite.py` (`CompositeModule`, `Part`) is the generic engine of a memo calculated by several parts. Each part
  keeps its method, criteria and wording; the parts run in order and read what the earlier ones publish; the inputs are
  one file with a section per part; markers carry the prefix of the part; outputs, figures, proposals, open matters and
  warnings are joined. An optional part runs only when its section is given, and the memo fills its markers
  (`absent_markers`). `electrical-design` and `energy-yield` are composites. `execution_order` lets a composite read
  optionally what one of its own parts publishes.
- `energy-yield` issues FV-MC-09 (delivery `09_Produccion_Energetica_y_Rendimiento` / `09_Energy_Yield`) with three
  parts: `site` (optional, Part I: incidence angle and declared obstacle losses, prefix `INC_`), `rows` (optional,
  Part II: shade between spaced rows, prefix `ROW_`, needs the layout) and `production` (Part III: losses, PR,
  production, uncertainty, degradation and use, no prefix). It replaces the former FV-MC-09 `sizing-production`,
  FV-MC-05-S `site-losses` and FV-MC-05-F `row-shading`, with the same numbers. FV-MC-01 is unchanged.
- The memo adds the monthly resource table, the transposition gain and the IEC 61724-1 indicators ($Y_r$, $Y_f$, $PR$,
  `indicators.py`) with three figures (`monthly_resource`, `performance_indicators`, `row_shading_loss`). Aspects
  without a method (low irradiance, LID and tolerance, unavailability, bifacial gain, wind, monthly DC energy, avoided
  CO2) are listed in `presenter.OPEN`: an `OPEN_...` marker, an open matter each (CHG-212).
- A manifest may declare `deferred` outputs: published, omittable, and given way whenever another listed module
  publishes them. `energy-yield` defers `shading.*` so that, on an existing structure, the shading study (FV-MC-05)
  gives the incidence and obstacle losses and the memo refuses its `site` section; elsewhere its Part I gives them.


## Site loads and foundations
- FV-MC-04-S `site-loads-foundations` (delivery folder `04_Cargas_del_Sitio_y_Fundaciones` / `04_Site_Loads_and_Foundations`,
  the prefix 04 is shared with `wind-action`, as in CHG-086) answers whether the site loads and the soil and corrosion
  conditions allow the frame. It requires `pv_module.model`, `pv_module.mechanical` and `design.conditions`, reads
  `wind.global_uplift` when a wind study publishes it, and publishes `snow.check`, `corrosion.declared`,
  `foundation.checks`, `water.check` and `dynamic.check` (each `status` pass, fail or open, the `missing` items and the values).
- It compares declared values only. The stored standards hold no corrosion pairing table, no number of tests per zone
  and no snow data, so those stay open matters naming what is missing; the rigid or flexible threshold is an input with
  its stored source (record R-028 of `knowledge/experts/cirsoc-102-25.json`). The dynamic response of a flexible frame
  is not calculated. Method and wording cover `ground`, `existing-structure`, `flat-roof` and `pitched-roof`.
- The consolidated report and the technical specification do not list it yet (CHG-087).

## Documents: the memos the client reads
A module calculates; a document writes. `core/documents.py` loads each `src/pvharness/documents/<folder>/document.json`:
an id, the delivery name per language and the parts, each one a module, the prefix its markers take in the document
template and optionally sections (a template of that module's markers, quoted by one marker). Each module keeps its
markers in `build/<module>/markers.json`; at the end of the run every document whose required parts ran (by default
its first part) is written from them, so a memo may quote modules that ran at any moment of the pipeline. A part that
did not run takes the text of `absent.<language>.json`. A part marked `quoted` lends only values: its module keeps its
own delivery and open matters. The open matters of a document are those of the parts it owns plus its own `open`
list. Captions are renumbered in order and only the figures the memo quotes are copied. The four memos are FV-MC-01 to
FV-MC-04 (PV-CR-01 to 04 in English); the module templates remain for the modules no document owns (CHG-216).

## Known limitations
- A failing module stops the run; earlier modules keep their new build files and `exchange.json` is not updated.
- `eligibility` checks do not yet verify catalogue wind load against site pressures.
- Presenters of the fit and selection modules expect the `Portrait` and `Landscape` orientations by name.
