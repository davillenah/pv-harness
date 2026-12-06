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
2. Order modules from `requires` / `publishes`; imported envelopes can satisfy requirements.
3. For each: parse, compute, publish, render, write.
4. Compare with the previous envelope and list changed outputs.
5. Write `.pvharness/build/exchange.json`.

## Incremental pipeline
A module is recalculated only when its fingerprint changes. The fingerprint covers: the code of the harness, the
module directory (also plugins outside `src/pvharness`), the module input schema, the inputs, the values it requires
or reads optionally, the template, the language, the project settings, the installation, the static assets and, for
modules that ignore user-defined areas, `layout.frame.user_defined`. Before a recalculation the build folder of the
module is cleared; a publish removes only the assets that the harness itself published earlier and that the new build
no longer has (tracked in `.pvharness/published/`). The PVGIS cache is not covered: a refreshed or deleted cache does
not recalculate anything, use `--all` to force it.

## Known limitations
- A failing module stops the run; earlier modules keep their new build files and `exchange.json` is not updated.
- `eligibility` checks do not yet verify catalogue wind load against site pressures.
- Presenters of the fit and selection modules expect the `Portrait` and `Landscape` orientations by name.
