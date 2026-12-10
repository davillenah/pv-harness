# Setting up a project

## Start
`python harness.py new <directory> --from <existing project>` keeps the modules and the wording and empties every
design value. Without `--from` the skeleton comes from `schemas/inputs`, so the wording must be written too.
Either way `.pvharness/pending-data.md` lists what is missing. Wording copied from another project must be reviewed: it can
mention that project.

## Implantation (`inputs/array-layout.json`)
Without `implantation` the array fills the reference structure. With it, the user defines the areas:

```json
"implantation": {"areas": [
  {"id": "A1", "name": "...", "origin_east_m": 0, "origin_north_m": 0, "row_bearing_deg": 90,
   "length_m": 20, "width_m": 5, "mode": "auto", "orientation": "portrait", "max_rows": 2,
   "exclusions": [{"name": "skylight", "along_m": 8, "across_m": 0, "length_m": 2, "width_m": 1}]},
  {"id": "A2", "name": "...", "origin_east_m": 0, "origin_north_m": -12, "row_bearing_deg": 90,
   "length_m": 10, "width_m": 3, "mode": "manual", "modules": [{"along_m": 1, "across_m": 0}]}
]}
```

`along_m` runs from the start of the area on its axis; `across_m` from that axis. Exclusions and modules are given by
their centre. `orientation` and `max_rows` are optional.

Limits: Overlap between areas is not checked. Row shading, wind zones and
quantities by structure length still describe the reference structure, and a warning says so. String circuit lengths
do use the real positions.

## Wording
Sentences that depend on the installation are `@@CLAUSE_<NAME>@@` markers filled from `output_text.clauses`.
The specification can compose them from its library:

```json
"clause_options": {"grid": "zero_export", "storage": "ready", "support": "canopy", "region": "argentina"}
```

Options: grid `zero_export` or `export`; storage `none` or `ready`; support `existing_structure`, `roof`, `ground`
or `canopy`; region `argentina` or `international`. A clause written in the inputs replaces the composed one.
Library wording is a starting point and needs professional review.

## Choosing modules
`project.json` lists the modules to run. Optional: `economic-evaluation`, `shading-wallace`,
`equipment-lists`, `technical-specification`. The design chain they read is required.

## What is in view
`project.json` and `inputs/` live in the hidden `.pvharness/` folder of the project (`python harness.py migrate <project>`
moves an older project there). The user sees only the one multidisciplinary form of the coordinator (at the language root)
and the memos; the checklist `pending-data.md` is internal, in `.pvharness/`. `"deliver": true` in the project file writes every memo and its figures in its delivery folder
(`05_Plane_Losses/FV-MC-05-S_Plane_Losses.md`) on every run; when a later module cannot run, the memos of those already
calculated are still written. They are working copies for the user to read, not an issued delivery (rule 21). Without `deliver`, only the paths under `publish` receive documents.

## System type
`project.json` declares `system_type`: `on-grid` (default), `off-grid` or `hybrid`. Modules that do not apply are
refused. `energy-storage` serves off-grid and hybrid; start its inputs from `example.<language>.json` in the module.

Limits: off-grid covers resource, modules, layout, wind, shading and storage. It has no inverter, charge controller,
protection, cable, list or specification studies, so its documents stay in draft. The balance is a monthly average,
not an hourly simulation.

## Simulations
`python harness.py simulate <project> [--offline]` runs the whole pipeline in the language the user chose (`language` in `project.json`, Spanish by default; `--lang` overrides it, and `--lang es en` makes both) and writes the next
`sim-NNN/` folder of the single folder `simulations/` (override: the `PVHARNESS_SIMULATIONS` variable). The number is
global: it does not depend on the project. The folder holds `es/` (`LEEME.md`) and `en/` (`README.md`), each with one
folder per memo and a summary with the state, the open matters and every numeric result that changed since the previous
simulation of the project, in its own language. Inputs, records, the build of each language, the council and
`rounds.json` are in its hidden `.pvharness/` folder.
`python harness.py simulate <project> --revise NNN [--reason "..."]` runs the pipeline again inside that folder:
it replaces only the memo folders and summaries it published, rebuilds the hidden build, keeps `.pvharness/council/`
(brief regenerated) and the number, and appends a round to `.pvharness/rounds.json`. A simulation of the old layout
(memos at the root) is first moved into `.pvharness/archive-old-layout/`. Both commands build in a staging folder, so a
failed run leaves nothing half done. Simulations are never versioned. `run` remains the development command and publishes where
`project.json` says.

The solution council is one of its stages: each simulation writes `.pvharness/council/brief.md` and stays a draft
until the user accepts its proposal, which must add a demand to those in force, recorded with `python harness.py council <project> propose <file>` and
`decide accepted|rejected`.

## Issue state
`python harness.py status <project>` shows `draft` while any module reports an open matter, with the list.

## Installation

`project.json` may describe the installation; every field is required when the section is present:

```json
"installation": {"mounting": "pitched-roof", "connection": "export", "phases": 1, "voltage": "low",
                 "inverter": "string", "country": "XX"}
```

Allowed values are in `core/installation.py`. A module without a method for them is not calculated and is listed as an
open matter. See `examples/`.

## Rows on a horizontal surface

`flat-roof` and `ground` installations declare in `design-basis.geometry.row_spacing` either the pitch between rows,
`{"pitch_m": 3.5}`, or the hours around solar noon of the winter solstice without shade between rows,
`{"no_shade_hours": 2}`. The surface is taken as horizontal, with one module per row in depth.

## Surfaces with their own plane

An area of `array-layout.implantation` may give `tilt_deg` and `azimuth_deg`. It is placed with them, and the set stays
a draft (wording in `output_text.areas.other_planes`) because energy, shading and strings use a single plane.

## Single phase

A single phase installation declares `phases` in every inverter candidate. The AC design computes it, but its template
is written for three phases, so the set stays a draft until that wording is adapted.

When rows are spaced, `array-layout.output_text.areas.row_shading` states the estimated direct shade between rows as an
open matter.
