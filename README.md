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
Migrated: FV-MC-01 to 12 and 05-W. They publish over the legacy documents.
The module memos are three: FV-MC-02 `module-fit` (how every candidate module physically fits the structure),
FV-MC-03 `module-selection` (which module is the best one) and FV-MC-03-L `array-layout` (where the selected module and the inverters are placed).
FV-MC-04-S `site-loads-foundations` compares the declared snow load, foundation tests, flood level and natural frequency with the module and support capacities; what the stored standards cannot decide stays an open matter.

The electrical design is one memo, FV-MC-06 `electrical-design` (DC + AC): it compares and selects the equipment, then Part I designs the strings, DC cables and protections, Part II the AC coupling, feeders and breakers, Part III short circuit and selectivity, Part IV raceways, Part V earthing and lightning, and Part VI communications and export control; a general summary table gathers every check, and sections without a method yet stay open (CHG-204). It replaces the former FV-MC-06, 07, 08 and 08-P.

Energy production is one memo, FV-MC-09 `energy-yield`: Part I incidence angle and declared obstacle losses, Part II shade between rows (only with spaced rows), Part III losses, Performance Ratio, monthly production, IEC 61724-1 indicators ($Y_r$, $Y_f$, $PR$), uncertainty, degradation and use of the energy; aspects without a method yet stay open (CHG-212). It replaces the former FV-MC-09, FV-MC-05-S and FV-MC-05-F; the solar resource memo FV-MC-01 is unchanged.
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

## Design handover and lists
The pipeline also writes equipment and cable lists. `python harness.py handoff ../00-projects/<project>/<language>/photovoltaic --profile cad-bim`
exports the design for the independent drawing and BIM harness: see `docs/handover.md`.

## What is not in this repository
Project inputs, images, published reports and golden reports are private (`projects/` is ignored). Create your own
project folder to run the modules; without one, most tests are skipped.
