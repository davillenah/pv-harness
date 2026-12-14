# pv-harness

Photovoltaic engineering harness. Self-contained calculation modules, project data kept apart, and a
versioned contract to talk to harnesses of other disciplines.

## Quick start
No installation needed:
```
python harness.py modules
python harness.py run ../00-projects/<project>/<language>/photovoltaic
python harness.py validate ../00-projects/<project>/<language>/photovoltaic/build/exchange.json
python harness.py knowledge search "IEC 61215"
python -m unittest discover -s tests -t .
```
Requires Python 3.11+, numpy and matplotlib. `pip install -e .` also provides the `pvharness` command.

## Layout
| Path | Content |
|---|---|
| `src/pvharness/core` | Engine: registry, pipeline, parameters, templating |
| `src/pvharness/contracts` | Communication contract |
| `src/pvharness/modules` | One self-contained plugin per memo |
| `src/pvharness/knowledge` | Research repository |
| `../00-projects/` | Data of each job, outside the harness (one sub-folder per discipline); `build/` is generated |
| `knowledge/research/` | Research already done |
| `.claude/agents/` | Engineering and platform agents |
| `tests/` | Unit, integration, golden and agent tests |
| `docs/` | Documentation |

## Documentation
[Architecture](docs/architecture.md) · [Coding standards](docs/coding-standards.md) ·
[Testing](docs/testing.md) · [Design parameters](docs/design-parameters.md) ·
[Communication contract](docs/communication-contract.md) · [Agents](docs/agents.md) ·
[Adding a module](docs/adding-a-module.md) · [Migration](docs/migration.md) · [Decisions](docs/adr)

## Status
The client receives four calculation memos (FV-MC in Spanish, PV-CR in English), written by documents
(`src/pvharness/documents/`) from the markers of the modules that calculate:

- FV-MC-01 / PV-CR-01 solar resource, climate and solar geometry: `solar-resource`, `design-basis` (climate),
  `surface-planes`, `array-layout`, `tracker-geometry`, `shading`, `shading-wallace` and the plane losses of `energy-yield`.
- FV-MC-02 / PV-CR-02 integrated electrical design, DC and AC: `electrical-design`, with the module comparison of
  `module-selection` and `module-fit`.
- FV-MC-03 / PV-CR-03 energy production and yield: `energy-yield`.
- FV-MC-04 / PV-CR-04 structural design, wind and snow: `wind-action` and `site-loads-foundations`; load
  combinations and the check of profiles, clamps, anchors and ballast stay open (CHG-217).

The economic evaluation (FV-MC-10), storage (FV-MC-13, FV-MC-14), the technical specification (FV-PET-01 / PV-PET-01)
and the equipment list (FV-LM-01 / PV-BOM-01) are still delivered by their modules. A module owned by an issued memo is
not delivered on its own. The consolidated report and the regulatory compliance memo were removed (CHG-214, CHG-215).

Reports in Spanish (default) or English: `python harness.py run ../00-projects/<project>/<language>/photovoltaic --lang en`.
Not implemented here: a second discipline. Drawings and BIM belong to another harness.

Results are preliminary until a licensed professional reviews and signs them.

## New projects
Blank projects, user-defined implantation areas, clause options and issue state: see `docs/project-setup.md`.

## Kinds of installation

The engine is generic; the engineering methods are not yet. `examples/README.md` states what is covered for each kind
of installation.

## Simulations and system types
`python harness.py simulate <project>` creates numbered, unversioned folders, all in `simulations/` with one global
number, with both languages inside (`es/`, `en/`), as the final user receives them. `--revise NNN` re-runs inside the
same folder and keeps its council.
Each simulation writes a brief for the solution council, has its own debate, which must add a demand to those in
force, and stays a draft until the user accepts the proposal (`python harness.py council <project>`).
Projects may be on-grid, off-grid or hybrid: see `docs/project-setup.md` for what each covers.

## Delivery of a real job
With `editables` in the project file every run writes the memos, the specification and the lists in the editable
tree of the job (one folder per memo with figures, cover, index, the client's Word template and the Markdown editor
project). `python harness.py layout <job>` creates the job tree and `python harness.py issue <project> --code ... --rev N`
issues `03_Entregables/Rev_N_<date>/` with Word and PDF documents, drawings, quotation and reference documents. See
`docs/delivery-layout.md`.

## Design handover and lists
The pipeline also writes equipment and cable lists. `python harness.py handoff ../00-projects/<project>/<language>/photovoltaic --profile cad-bim`
exports the design for the independent drawing and BIM harness: see `docs/handover.md`.

## What is not in this repository
Project inputs, images, published reports and golden reports are private (`projects/` is ignored). Create your own
project folder to run the modules; without one, most tests are skipped.
