---
name: brainstorm
description: Make the three photovoltaic experts research, propose, challenge each other and return one solution proposal for the user to accept or reject.
---

# Brainstorm a solution

Invoking this skill convenes the council described in `docs/council.md`: `pv-ongrid-expert`, `pv-offgrid-expert`,
`pv-works-expert`. No other agents. The council recommends and never decides: the user decides. Nothing in a project,
its inputs, configuration or documents changes before an explicit acceptance.

## 1. Brief
Write the problem, goals, constraints and what is unknown. Remove names of people, companies, clients, sites and
project identifiers. Ask the user only for what blocks any proposal.

## 2. Memory first; research only a concrete gap
Run `python harness.py standards search <words>` for the values of the codes involved. Run `python harness.py library`; if documents are pending, follow the `study-library` skill first. The files in
`library/memory/` are memory too, and prevail over secondary web findings. Also read `knowledge/council/`, the generic
patterns, trade-offs and lessons of earlier debates.

List what is stored, for each expert file and `knowledge/research/`:
`python harness.py knowledge --file knowledge/experts/<name>.json list` (for works, the folder: `--file knowledge/experts/works list`)
Then name the gaps: `python harness.py knowledge gaps`.
If the memory answers the brief, **do not search**: go to step 3 and propose from it.
Otherwise give each expert only the missing questions in **research** mode, one point search per gap, with the stored
list as excluded. Research is never launched by default and never to repeat a stored question.
Research is worldwide. Record every result, failed searches included:
`python harness.py knowledge --file knowledge/experts/<name>.json import <results.json>`

## 3. Propose
Start the three in parallel in **propose** mode with the same brief. They do not see each other. Each answers the
common matrix of `docs/council.md` for its own area: generation, technical risk, constructability, operation and
maintenance, regulatory compliance, scalability, CAPEX, OPEX, uncertainties and missing data.

## 4. Challenge
Send each one the other two proposals in **challenge** mode. A new round happens only for a relevant objection, new
evidence, a rejection by the user or an unresolved conflict; never for a marginal optimisation. No more than two
rounds without asking.

## 5. Synthesis
You write it, in the language of the user, with the headings of `docs/council.md`:
- recommended alternative, with the conservative and the lowest-cost alternatives when they are reasonable;
- `## Known`, `## Assumed`, `## Missing data`, `## Risks`: never a recommendation without them;
- traceability: what each expert recommended, their objections, which arguments were accepted or discarded and why,
  and why each discarded alternative was discarded;
- `## Disagreements`, each tagged `[closed]`, `[open]` or `[strategic]`, with both arguments;
- `## Sensitivity`: when it depends strongly on a parameter, where the recommendation changes;
- `## Decision asked` of the user.

## 6. Decision
Wait for the user. For a project, record the proposal and the answer with
`python harness.py council projects/<project> propose <file>` and `decide`; the engine warns about a missing
heading. Generic lessons worth keeping go to `knowledge/council/`, never a datum of a project.

**Rejected:** ask why if unclear, then research again, only questions that are not stored: other technologies,
architectures, countries or sources that address the objection. Never ask a stored question again; a `not_found` one
only from a different angle, worded as a new question. Then repeat steps 3 to 5 with a different solution. Record the proposal and the decision with the
project, never in this repository if they hold project data.
