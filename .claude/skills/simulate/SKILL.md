---
name: simulate
description: Run a simulation for an end user project, with the debate of the solution council as one of its stages. Use whenever the user asks to simulate or design a project.
---

# Simulate a project

Invoking this skill authorises the council (`pv-ongrid-expert`, `pv-offgrid-expert`, `pv-works-expert`) for the
debate of each simulation.

0. A simulation is always of a realistic example project with fictitious data, and goes to `simulations/`
   with the next global number. Never delete or recreate a simulation folder.
1. `python harness.py simulate projects/<project>` (add `--offline` or `--lang en` as asked). Never write or edit a
   file inside a simulation folder.
2. Debate it: follow the `brainstorm` skill, starting from `.pvharness/council/brief.md` of the new simulation,
   without names of people, companies, clients, sites or project identifiers. The experts answer every demand in
   force and propose new ones; a demand on a published number ends with `[check: production.annual >= 10000]`, so that
   the engine states in the next brief whether it is met. A claim that neither the brief nor the stored knowledge supports is marked as
   unverified or left out.
3. Write the synthesis to a temporary file in English. Its first line says the recommendation in one sentence; a
   `## Problem` section states the problem of this exercise in a few sentences (the summary of the simulation shows
   it first, then the rest of the proposal); under
   the heading `## New demands` it lists, as bullets, what this debate adds. Record it:
   `python harness.py council projects/<project> propose <file>`. The engine refuses a proposal that adds no demand
   and updates the simulation. Tell it to the user in their language.
4. Wait for the user. Record the answer:
   `python harness.py council projects/<project> decide accepted` or `decide rejected --reason "..."`.
   Rejected: debate again with a different solution that meets the reason. Accepted: change in the project inputs only
   what the accepted proposal says, and the next simulation reflects it.
5. Report the state of the simulation, its open matters and the progress since the previous one.

Each level of demand also runs another kind of installation: `python harness.py run examples/<example> --lang en`
on a copy of the example the previous level did not use, and report what it could not calculate.

An accepted proposal is a decision of the user, not an approval of the engineering.
