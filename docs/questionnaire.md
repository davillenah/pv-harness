# Questionnaire of the council

The experts of the council cannot invent facts of the site (a cable length, an earthing system). They write them as
questions and the user answers in an HTML form that lives inside the project.

- Data: `<project>/.pvharness/questionnaire/` (questions, answers, history), hidden with the inputs. Nothing of it is in view.
- `python harness.py questionnaire <project> add <questions.json>` records the questions of the council. Each one has
  `id`, `label`, `type` (`number`, `text`, `choice`, `list`, `note`), `expert`, `path` (`<input file>.<value path>`, it
  must exist in the inputs), and optionally `unit`, `min`, `max`, `help`, `why`, `proposed`, `options`. Wording may be
  one text or `{"es": ..., "en": ...}`. A known id is replaced and opens again.
- This harness draws no form. The only form of a project is the multidisciplinary one of the coordinator
  (`python harness.py form <project>` there), built from `questions.json`; its answers come back with `form-apply`.
- `... apply` checks every answer (type, range, option) and only then copies them into the inputs; one wrong answer
  changes nothing. Notes go to `notes.json`; `applied.json` keeps the history.
- `... status` counts open and applied questions. Run the project again after `apply`.
- Questions come from the council: an expert returns an unknown site fact as `OPEN` and the question is recorded here
  with its source path, never as an invented value.
