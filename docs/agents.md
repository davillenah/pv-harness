# Agents

Definitions in `.claude/agents/`, usable by Claude Code when it is opened in `pv-harness`.

| Team | Agent | Role | Can write |
|---|---|---|---|
| engineering | `discipline-expert` | judgement, guides research, records knowledge | knowledge base (CLI) |
| engineering | `researcher` | one question, Haiku, low effort, at most 2 | no |
| platform | `developer` | code, tests, documentation | yes |
| platform | `auditor` | independent review | no |
| platform | `verifier` | runs tests, pipelines and privacy check | no |

Rules for all of them: `CLAUDE.md`. They are started only on demand; running a module starts none.

`Bash` and `Agent` permissions cannot be narrowed by the definition itself: the limit on what the
expert changes is an instruction, not an enforcement.

## Planned, not created
Report writer, technical reviewer, maintenance. Create them when there is recurring work.
There is no coordinator agent: the main session coordinates through the `sprint-loop` skill. Drawing agents
belong to the drawing harness.
