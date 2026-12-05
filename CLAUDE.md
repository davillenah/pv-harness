# pv-harness: rules for every agent and contributor

Photovoltaic engineering harness: Python 3.11+, standard library engine, numpy and matplotlib for the modules.
Each module is a self-contained plugin that renders a calculation report from private project inputs.

Read `docs/coding-standards.md` and `docs/testing.md` before changing anything. These rules are mandatory.

1. Code, comments, tests and documentation are written in English. Report content (templates) is Spanish, with an English translation.
2. Clean code and SOLID. The engine (`core/`, `contracts/`) never depends on a concrete module.
3. No design value is hard-coded: it is a validated parameter read from the project inputs.
4. Domain code is pure: no file access, no formatting.
5. A template is never written by code. Edit a template only when the user asks for it.
6. Templates hold no project data, only `@@MARKERS@@`.
7. Every change ships with tests. All tests pass before the work is called done.
8. Golden files change only on purpose, with the diff explained to the user.
9. Harnesses of other disciplines are reached only through the communication contract.
10. Research: consult `knowledge/research.json` first; record every result, including failed searches.
11. Never put names of people, companies, clients, sites or project identifiers in web searches.
12. No agent approves engineering. A licensed professional signs.
13. The repository holds the harness only: never project data, reports, images, documents or drawings.
14. `workspace/` is personal and unversioned. Nothing in `src/` or `tests/` may depend on it.

## Commands
| Purpose | Command |
|---|---|
| Run a project | `python harness.py run projects/<project> [--lang en] [--offline]` |
| Tests | `python -m unittest discover -s tests -t .` |
| Update golden files, on purpose | `python -m tests.golden.update` |
| Check that nothing private would be published | `python tools/check_privacy.py` |
| Export the design for another harness | `python harness.py handoff projects/<project> --profile cad-bim` |
| Regenerate input schemas | `python harness.py schemas projects/<project>` |

## Languages
Spanish is the default. English uses `template.en.md` and `inputs/i18n/en/`. See `docs/architecture.md`.

## Git
`main` is the published branch. Commit and push only when the user asks. See `.claude/rules/git-workflow.md`.

## Work tracking
`docs/agile/`: product backlog, sprint backlog, findings, definition of done. See `.claude/rules/change-tracking.md`.
