"""The questionnaire of a project: what the council needs from the user, answered in a form inside the project.

The experts of the council name the facts they cannot invent (a cable length, an earthing system) as questions.
The engine records them in ``<project>/.pvharness/questionnaire/questions.json`` and later copies the saved answers
into the inputs of the project, checking each one. The data is internal and hidden. This harness draws no form: the
only form of a project is the multidisciplinary one, built by the coordinator from these questions.
"""
import hashlib
import json
import re
from datetime import date

from pvharness.core.errors import QuestionnaireError
from pvharness.core.project import QUESTIONNAIRE_FOLDER, Project
from pvharness.core.storage import read_json

FOLDER = QUESTIONNAIRE_FOLDER  # kept for those who import it; Project owns the name
QUESTIONS, ANSWERS, APPLIED, NOTES = "questions.json", "answers.json", "applied.json", "notes.json"
TYPES = ("number", "text", "choice", "list", "note")
OPEN, APPLIED_STATUS = "open", "applied"
SLUG = re.compile(r"^[a-z0-9][a-z0-9-]{1,63}$")
KEEP_OUT = "*\n"  # the folder ignores itself, wherever the project lives
NOT_APPLICABLE = "N/A"  # an answer that says the value does not apply to this installation: it is recorded, never applied
FORM_EXPERT = "input-form"
WORDING = ("output_text", "clause_options")  # wording, not data: never asked in the input form


def _text(value, language):
    """A wording that is a text or one text per language."""
    if isinstance(value, dict):
        return value.get(language) or value.get("en") or next(iter(value.values()), "")
    return value or ""


def _number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _check_options(raw):
    options = raw.get("options")
    if raw["type"] != "choice":
        return None
    if not isinstance(options, list) or len(options) < 2:
        raise QuestionnaireError(f"{raw['id']}: a choice needs at least two options")
    return [{"value": o, "label": o} if isinstance(o, str) else {"value": o["value"], "label": o.get("label", o["value"])}
            for o in options]


def _clean(raw):
    """One validated question, with the fields of the form."""
    if not isinstance(raw, dict):
        raise QuestionnaireError("each question is an object")
    for key in ("id", "label", "type", "expert"):
        if not raw.get(key):
            raise QuestionnaireError(f"{raw.get('id', '?')}: {key} is required")
    if not SLUG.match(raw["id"]):
        raise QuestionnaireError(f"{raw['id']}: the id is lower case letters, digits and hyphens")
    if raw["type"] not in TYPES:
        raise QuestionnaireError(f"{raw['id']}: type must be one of {', '.join(TYPES)}")
    if raw["type"] != "note" and not raw.get("path"):
        raise QuestionnaireError(f"{raw['id']}: an answer that is not a note needs the path of the input it fills")
    clean = {key: raw[key] for key in ("id", "label", "type", "expert", "path", "unit", "help", "why", "proposed",
                                       "source", "min", "max", "format", "group") if key in raw}
    clean["options"] = _check_options(raw)
    clean["status"] = OPEN
    return clean


def _directory(project_directory):
    return Project.questionnaire_directory(project_directory)


def recorded(project_directory):
    """The questions recorded for a project (None when it has none) and its saved answers: what ``show`` reports."""
    path = _directory(project_directory) / QUESTIONS
    return (read_json(path) if path.is_file() else None), _saved_answers(project_directory)


def _load_questions(project_directory):
    path = _directory(project_directory) / QUESTIONS
    return read_json(path) if path.is_file() else []


def _walk(node, keys, path):
    for key in keys:
        index = int(key) if isinstance(node, list) and key.isdigit() else key
        try:
            node = node[index]
        except (KeyError, IndexError, TypeError) as error:
            raise QuestionnaireError(f"{path}: this value is not in the inputs of the project") from error
    return node


def _locate(project_directory, path):
    """Input file, its content, the container of the value and its key, for ``module.section.name``."""
    module, *keys = path.split(".")
    file = Project.inputs_file(project_directory, module)
    if not keys or not file.is_file():
        raise QuestionnaireError(f"{path}: use <module>.<value path> of an input file of the project")
    data = read_json(file)
    container = _walk(data, keys[:-1], path)
    _walk(container, keys[-1:], path)
    last = int(keys[-1]) if isinstance(container, list) else keys[-1]
    return file, data, container, last


def add(project_directory, raw_questions):
    """Record the questions of the council. A known id is replaced and its status goes back to open."""
    if not isinstance(raw_questions, list) or not raw_questions:
        raise QuestionnaireError("give a list with at least one question")
    cleaned = [_clean(raw) for raw in raw_questions]
    for question in cleaned:
        if question.get("path"):
            _locate(project_directory, question["path"])
    known = {q["id"]: q for q in _load_questions(project_directory)}
    for question in cleaned:
        known[question["id"]] = question
    Project.write_questionnaire(project_directory, QUESTIONS, list(known.values()))
    Project.write_questionnaire_text(project_directory, ".gitignore", KEEP_OUT)
    return [q["id"] for q in cleaned]


def _saved_answers(project_directory):
    path = _directory(project_directory) / ANSWERS
    return read_json(path) if path.is_file() else {}


def _value(question, answer):
    """The answer checked against its question, or an error that names it."""
    name, kind = question["id"], question["type"]
    if question.get("format") == "bool":
        if answer not in ("true", "false"):
            raise QuestionnaireError(f"{name}: choose true or false")
        return answer == "true"
    if question.get("format") == "json":
        try:
            return json.loads(answer) if isinstance(answer, str) else answer
        except ValueError as error:
            raise QuestionnaireError(f"{name}: write a JSON value") from error
    low, high = question.get("min"), question.get("max")
    if kind in ("text", "note"):
        if not isinstance(answer, str) or not answer.strip():
            raise QuestionnaireError(f"{name}: write a text")
        return answer.strip()
    if kind == "choice":
        if answer not in [o["value"] for o in question["options"]]:
            raise QuestionnaireError(f"{name}: choose one of the options")
        return answer
    numbers = answer if kind == "list" else [answer]
    if kind == "list" and (not isinstance(answer, list) or not answer):
        raise QuestionnaireError(f"{name}: give a list of numbers")
    for item in numbers:
        if not _number(item) or (low is not None and item < low) or (high is not None and item > high):
            raise QuestionnaireError(f"{name}: a number between {low} and {high} is needed")
    return answer


def _unanswered(answer):
    return answer is None or answer == "" or answer == []


def _not_applicable(answer):
    return isinstance(answer, str) and answer.strip().upper() == NOT_APPLICABLE


def _assign(data, path, value):
    keys = path.split(".")[1:]
    container = _walk(data, keys[:-1], path)
    container[int(keys[-1]) if isinstance(container, list) else keys[-1]] = value


def apply(project_directory, given_answers=None):
    """Copy the saved answers into the inputs, after checking all of them. Returns the ids applied.

    ``given_answers`` are the answers of whoever collected them: they are saved first as this project's answers, so the
    collector never writes inside the hidden folder."""
    if given_answers is not None:
        if not isinstance(given_answers, dict):
            raise QuestionnaireError("the answers must be an object of question id and answer")
        Project.write_questionnaire(project_directory, ANSWERS, given_answers)
    answers = _saved_answers(project_directory)
    questions = {q["id"]: q for q in _load_questions(project_directory)}
    unknown = sorted(set(answers) - set(questions))
    if unknown:
        raise QuestionnaireError("answers without a question: " + ", ".join(unknown))
    given = {i: _value(questions[i], a) for i, a in answers.items() if not _unanswered(a) and not _not_applicable(a)}
    files, notes = {}, {}
    not_applicable = sorted(i for i, a in answers.items() if _not_applicable(a))
    if not_applicable:
        notes["not-applicable"] = not_applicable
    for identifier, value in given.items():
        path = questions[identifier].get("path")
        if not path:
            notes[identifier] = value
            continue
        file = _locate(project_directory, path)[0]
        _assign(files.setdefault(path.split(".")[0], read_json(file)), path, value)
    return _store(project_directory, questions, given, files, notes)


def _store(project_directory, questions, given, files, notes):
    for module_id, data in files.items():
        Project.write_inputs(project_directory, module_id, data)
    folder = _directory(project_directory)
    if notes:
        kept = read_json(folder / NOTES) if (folder / NOTES).is_file() else {}
        Project.write_questionnaire(project_directory, NOTES, {**kept, **notes})
    for identifier in given:
        questions[identifier]["status"] = APPLIED_STATUS
    Project.write_questionnaire(project_directory, QUESTIONS, list(questions.values()))
    history = read_json(folder / APPLIED) if (folder / APPLIED).is_file() else []
    Project.write_questionnaire(project_directory, APPLIED, history + [{"date": date.today().isoformat(), "answers": given}])
    return list(given)


def counts(project_directory):
    """How many questions are open and how many already applied."""
    found = {OPEN: 0, APPLIED_STATUS: 0}
    for question in _load_questions(project_directory):
        found[question["status"]] += 1
    return found


# ---------------------------------------------------------------- the complete input form
def _slug(text):
    return re.sub(r"-+", "-", re.sub(r"[^a-z0-9]+", "-", text.lower())).strip("-")


def form_id(path):
    """A stable id for the question of an input path, short enough for the form."""
    digest = hashlib.sha1(path.encode("utf-8")).hexdigest()[:8]
    return f"in-{digest}-{_slug(path)[-50:]}".rstrip("-")[:64].rstrip("-")


def _kind(schema):
    """The type of the question and the format its answer is read back with."""
    kind = (schema or {}).get("type")
    if (schema or {}).get("enum") and len(schema["enum"]) >= 2:
        return "choice", None
    if kind in ("number", "integer"):
        return "number", None
    if kind == "boolean":
        return "choice", "bool"
    if kind == "array":
        items = schema.get("items", {}).get("type")
        return ("list", None) if items in ("number", "integer") else ("text", "json")
    if kind == "string":
        return "text", None
    return "text", "json"


def _leaves(value, schema, keys):
    """Every data value of an input file: (keys, value, schema). Wording sections are left out."""
    if isinstance(value, dict):
        for key, item in value.items():
            if key in WORDING:
                continue
            yield from _leaves(item, ((schema or {}).get("properties") or {}).get(key), keys + [key])
    elif isinstance(value, list) and value and isinstance(value[0], dict):
        for index, item in enumerate(value):
            yield from _leaves(item, (schema or {}).get("items"), keys + [str(index)])
    else:
        yield keys, value, schema


def _shown(value, fmt):
    if value in (None, "") or value == []:
        return None
    if fmt == "bool":
        return "true" if value else "false"
    if fmt == "json":
        return json.dumps(value, ensure_ascii=False)
    return value


def input_form(project_directory, module_ids, schemas, other_modules=()):
    """Record one question for every data value of the inputs of the project, with the values already known saved as
    answers, and one note per module of the harness that this installation leaves out, answered N/A. Returns
    (questions, answered, not applicable). ``schemas`` maps a module id to its input schema (or None)."""
    questions, answers = [], {}
    for module_id in module_ids:
        file = Project.inputs_file(project_directory, module_id)
        if not file.is_file():
            continue
        for keys, value, schema in _leaves(read_json(file), schemas.get(module_id), []):
            path = ".".join([module_id] + keys)
            kind, fmt = _kind(schema)
            label = " \u203a ".join([module_id] + [str(int(k) + 1) if k.isdigit() else k for k in keys])
            question = {"id": form_id(path), "label": label, "type": kind, "expert": FORM_EXPERT, "path": path, "group": module_id}
            if fmt:
                question["format"] = fmt
            if fmt == "bool":
                question["options"] = ["true", "false"]
            elif kind == "choice":
                question["options"] = [str(o) for o in schema["enum"]]
            questions.append(question)
            shown = _shown(value, fmt)
            if shown is not None:
                answers[question["id"]] = shown
    for module_id in other_modules:
        identifier = f"module-{_slug(module_id)}"[:64]
        questions.append({"id": identifier, "label": f"{module_id}: study not run for this installation", "type": "note",
                          "expert": FORM_EXPERT, "group": module_id})
        answers[identifier] = NOT_APPLICABLE
    add(project_directory, questions)
    saved = _saved_answers(project_directory)
    Project.write_questionnaire(project_directory, ANSWERS, {**saved, **answers})
    blank = sum(1 for q in questions if q["id"] not in answers)
    return len(questions), len(answers) - len(other_modules), blank
