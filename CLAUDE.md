# pv-harness: rules for every agent and contributor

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

Run the tests: `python -m unittest discover -s tests -t .`
