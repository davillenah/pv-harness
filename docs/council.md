# The council

The council is the standard mechanism of the harness for any relevant technical decision. The `brainstorm` skill is one
way to convene it; the simulation stage that debates the design of a project is another. It reduces uncertainty and
**recommends**. It never decides: the decision belongs to the user and to the licensed professional who signs. It
never changes a project, an input, a configuration or a document; a proposal is a candidate decision, and nothing
moves before an explicit acceptance.

## When it is convened
Selection of technology, photovoltaic architectures, integration decisions, expansion strategies, resolution of
technical conflicts and the validation before an important delivery.

## Members and what each one evaluates
| Member | Evaluates |
|---|---|
| `pv-ongrid-expert` | energy production, grid connection, grid codes, protections, electrical architecture, regulatory risk of interconnection |
| `pv-offgrid-expert` | autonomy, storage, firm energy, reliability, islanded modes |
| `pv-works-expert` | constructability, assembly, permits, safety, maintenance, costs (see `docs/works-review.md`) |

A member whose area is not touched by the brief says so in one line instead of filling the section.

## Common evaluation matrix
Every proposal answers the same ten criteria, each one in a line, with its kind of statement (`docs/evidence.md`):
energy generation, technical risk, constructability, operation and maintenance, regulatory compliance,
scalability, CAPEX, OPEX, uncertainties, missing data. A criterion with no data is written as missing data, never
filled with a guess.

## Memory first, research only a concrete gap
Stored knowledge, then the gaps it leaves, then a point search for each gap, then the memory is updated:
`knowledge gaps`, `knowledge check`, `knowledge search`. Research is never launched by default and a stored question
is never asked again. Generic reusable lessons of a debate may go to `knowledge/council/` (`decision-patterns`,
`tradeoffs`, `historical-lessons`): never a result, a name or any datum of a project.

## Rounds
A new round happens only for one of these reasons: a relevant objection, new evidence, a rejection by the user, or a
conflict that is still unresolved. A marginal optimisation is not a reason. No more than two rounds without asking.

## Synthesis
It is written in the language of the user and answers, in this order:
1. **Recommendation** and why, with the alternatives: the recommended one, the conservative one and the lowest-cost
   one, whenever reasonable options exist.
2. **Known**, **Assumed**, **Missing data** and **Risks**: no recommendation without saying what is known, what is
   assumed and what is still uncertain.
3. **Traceability**: what each member recommended, which objections they raised, which arguments were accepted or
   discarded and why. An alternative is discarded with its reasons (for example: high maintenance risk, higher cost,
   same energy production).
4. **Disagreements**, each one tagged:
   - `[closed]`: enough evidence, the council converged;
   - `[open]`: data is missing, the decision needs more information;
   - `[strategic]`: several valid alternatives, the choice belongs to the user.
5. **Sensitivity**, when the proposal depends strongly on a parameter (battery price, grid capacity, available area,
   demand, solar resource): the range in which the recommendation changes.
6. **Decision asked of the user.**

The proposal that is recorded with `harness.py council` carries these headings (`## Known`, `## Assumed`,
`## Missing data`, `## Risks`, `## Alternatives`, `## Disagreements`, `## Sensitivity`, `## Decision asked`). The
engine warns when one is missing; it never blocks.

A synthesis must be able to answer: what was proposed, why, what risks it has, which alternatives existed, why they
were discarded, what information is still missing and what decision the user must take.
