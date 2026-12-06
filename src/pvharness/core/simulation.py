"""Numbered simulations: each one is a folder exactly as the final user receives it.

Every simulation of every project lives in one folder, ``simulations/sim-NNN/`` (override: the
``PVHARNESS_SIMULATIONS`` variable), with one global number. Each holds one folder per discipline and a summary;
everything internal, including the id of its project, goes to a hidden folder inside it. Simulations are never
versioned and are never overwritten.
"""
import datetime
import os
import re
import shutil
from dataclasses import dataclass, replace
from pathlib import Path

from pvharness.core import templating
from pvharness.core.council import (ACCEPTED, NOT_HELD, PROPOSED, REJECTED, Council, brief, problem_of,
                                    without_problem)
from pvharness.core.errors import CouncilError
from pvharness.core.hidden import INTERNAL, ensure_internal
from pvharness.core.language import DEFAULT
from pvharness.core.pipeline import DRAFT, EXCHANGE_FILE, ISSUABLE, REPORT_FILE, STATUS_FILE, Pipeline
from pvharness.core.storage import read_json, read_text, write_json, write_text

SIMULATIONS_VARIABLE = "PVHARNESS_SIMULATIONS"
HARNESS_ROOT = Path(__file__).resolve().parents[3]
SUMMARY = {"es": "LEEME.md", "en": "README.md"}
WORDS = {"es": dict(draft="BORRADOR", issuable="EMITIBLE", none="–", nothing="No quedan asuntos abiertos.",
                    first="Primera simulación", open="Asuntos abiertos", state="Estado"),
         "en": dict(draft="DRAFT", issuable="ISSUABLE", none="–", nothing="No matter remains open.",
                    first="First simulation", open="Open matters", state="State")}
COUNCIL = {"es": {NOT_HELD: "Falta el debate del consejo de soluciones sobre este diseño.",
                  PROPOSED: "Hay una propuesta del consejo de soluciones que espera su decisión.",
                  REJECTED: "La última propuesta del consejo de soluciones fue rechazada: falta una alternativa."},
           "en": {NOT_HELD: "The solution council has not debated this design.",
                  PROPOSED: "A proposal of the solution council waits for your decision.",
                  REJECTED: "The latest proposal of the solution council was rejected: an alternative is missing."}}
NO_PROBLEM = {"es": "El consejo de soluciones no redactó el problema de esta simulación.",
              "en": "The solution council did not write the problem of this simulation."}
DECISION = {"es": {PROPOSED: "Propuesta a la espera de su decisión.", ACCEPTED: "Propuesta aceptada.",
                   REJECTED: "Propuesta rechazada. Motivo: {reason}"},
            "en": {PROPOSED: "Proposal waiting for your decision.", ACCEPTED: "Proposal accepted.",
                   REJECTED: "Proposal rejected. Reason: {reason}"}}
COUNCIL_LABEL = {"es": "Consejo de soluciones", "en": "Solution council"}
COUNCIL_KEY = "council"
RECORD = "simulation.json"
TEMPLATES = Path(__file__).parent / "delivery"
NAME = re.compile(r"^sim-(\d{3,})$")


@dataclass(frozen=True)
class Simulation:
    number: int
    directory: Path
    reports: list
    status: dict


def existing(container):
    """Simulation folders in numeric order."""
    if not container.is_dir():
        return []
    found = [(int(m.group(1)), p) for p in container.iterdir() if p.is_dir() and (m := NAME.match(p.name))]
    return [path for _, path in sorted(found)]


def default_root():
    """The single folder that holds every simulation."""
    return Path(os.environ.get(SIMULATIONS_VARIABLE) or HARNESS_ROOT / "simulations")


def number_of(path):
    return int(NAME.match(path.name).group(1))


def of_project(root, project_id):
    """Simulations of one project, in numeric order."""
    found = []
    for path in existing(root):
        record = path / INTERNAL / RECORD
        if record.is_file() and read_json(record).get("project") == project_id:
            found.append(path)
    return found


def latest_number(project, root=None):
    """Number of the newest simulation of a project, or 0."""
    found = of_project(root or default_root(), project.id)
    return number_of(found[-1]) if found else 0


def _write_brief(project, number, internal):
    build, council = internal / "build", Council(project.directory)
    folder = internal / COUNCIL_KEY
    folder.mkdir(exist_ok=True)
    kind = project.system_type
    if project.installation:
        kind += f" ({project.installation.describe()})"
    text = brief(project.system_type, number, read_json(build / STATUS_FILE), read_json(build / EXCHANGE_FILE),
                 council.proposals(), council.demands(project.system_type))
    write_text(folder / "brief.md", text.replace(f"System type: {project.system_type}.", f"System type: {kind}.", 1))


def _hold_council(project, number, internal, language):
    """The simulation stays a draft until the proposal of its own debate is accepted."""
    build, council = internal / "build", Council(project.directory)
    status = read_json(build / STATUS_FILE)
    status["blockers"].pop(COUNCIL_KEY, None)
    state = council.state(project.system_type, number)
    if state != ACCEPTED:
        status["blockers"][COUNCIL_KEY] = [COUNCIL[language][state]]
    status["state"] = DRAFT if status["blockers"] else ISSUABLE
    write_json(build / STATUS_FILE, status)
    entry = council.current(project.system_type, number)
    if entry:
        write_text(internal / COUNCIL_KEY / "proposal.md",
                   f"Status: {entry['status']}. {entry['reason']}".strip() + "\n\n" + entry["summary"] + "\n")


def _delivery(manifest, language):
    folder, name = manifest.delivery.get(language, (manifest.id, manifest.id))
    return folder, name


def _deliver(target, build, manifests, language):
    for manifest in manifests:
        if not (build / manifest.id / REPORT_FILE).is_file():
            continue  # no method for this installation: nothing to deliver
        folder, name = _delivery(manifest, language)
        destination = target / folder
        destination.mkdir(exist_ok=True)
        shutil.copyfile(build / manifest.id / REPORT_FILE, destination / f"{name}.md")
        assets = build / manifest.id / "assets"
        if assets.is_dir() and any(assets.iterdir()):
            shutil.copytree(assets, destination / "assets", dirs_exist_ok=True)


def _numeric(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _figures(exchange):
    """Every numeric result, and the numeric fields of each item of a list of items that have an ``id``."""
    found = {}
    for module in exchange["modules"]:
        for output in module["outputs"]:
            value = output["value"]
            if _numeric(value):
                found[output["name"]] = value
            elif isinstance(value, list) and value and all(isinstance(i, dict) and "id" in i for i in value):
                for item in value:
                    found.update({f"{output['name']}.{item['id']}.{key}": number
                                  for key, number in item.items() if _numeric(number)})
    return found


def _count(status):
    return sum(len(matters) for matters in status["blockers"].values())


def _progress(previous, exchange, status, words):
    """What changed since the previous simulation: open matters, state and every numeric result."""
    if previous is None:
        return [(words["first"], words["none"], words["none"])]
    build = previous / INTERNAL / "build"
    before_status, before = read_json(build / STATUS_FILE), _figures(read_json(build / EXCHANGE_FILE))
    rows = [(words["state"], words[before_status["state"]], words[status["state"]]),
            (words["open"], _count(before_status), _count(status))]
    now = _figures(exchange)
    for name in sorted(set(before) | set(now)):
        old, new = before.get(name), now.get(name)
        if old != new:
            rows.append((name, words["none"] if old is None else f"{old:.6g}",
                         words["none"] if new is None else f"{new:.6g}"))
    return rows


def _summary(target, number, project, manifests, language, previous, build):
    words, status = WORDS[language], read_json(build / STATUS_FILE)
    rows = lambda items: "\n".join("| " + " | ".join(str(c) for c in row) + " |" for row in items)
    documents = [(*_delivery(m, language), len(status["blockers"].get(m.id, ()))) for m in manifests
                 if (build / m.id / REPORT_FILE).is_file()]
    matters = [f"- **{_delivery(self_, language)[1]}:** {text}" for self_ in manifests
               for text in status["blockers"].get(self_.id, ())]
    matters += [f"- **{COUNCIL_LABEL[language]}:** {text}" for text in status["blockers"].get(COUNCIL_KEY, ())]
    entry = Council(project.directory).current(project.system_type, number)
    problem = (problem_of(entry["summary"]) if entry else "") or NO_PROBLEM[language]
    proposal = (DECISION[language][entry["status"]].format(reason=entry["reason"]) + "\n\n"
                + without_problem(entry["summary"])) if entry else COUNCIL[language][NOT_HELD]
    template = TEMPLATES / f"template.{language}.md"
    markers = dict(NUMBER=f"{number:03d}", PROJECT=project.id, DATE=datetime.date.today().isoformat(),
                   SYSTEM=project.system_type, STATE=words[status["state"]], OPEN=_count(status),
                   PROBLEM=problem, PROPOSAL=proposal, ROWS_DOCUMENTS=rows(documents),
                   ROWS_PROGRESS=rows(_progress(previous, read_json(build / EXCHANGE_FILE), status, words)),
                   LIST_BLOCKERS="\n".join(matters) or words["nothing"])
    write_text(target / SUMMARY[language], templating.render(read_text(template), markers))
    return status


def simulate(project, registry, language=DEFAULT, draw_figures=True, transport=None, root=None):
    """Run the whole design into the next ``sim-NNN`` folder. A failed run leaves no folder behind."""
    container = Path(root) if root else default_root()
    container.mkdir(parents=True, exist_ok=True)
    write_text(container / ".gitignore", "*\n")
    everything = existing(container)
    earlier = of_project(container, project.id)
    number = number_of(everything[-1]) + 1 if everything else 1
    target = container / f"sim-{number:03d}"
    target.mkdir()
    try:
        internal = ensure_internal(target)
        build = internal / "build"
        isolated = replace(project, publish={})
        pipeline = Pipeline(isolated, registry, build_directory=build, draw_figures=draw_figures, transport=transport,
                            report_language=language)
        reports = pipeline.run()
        shutil.copytree(project.directory / "inputs", internal / "inputs")
        write_json(internal / "project.json", read_json(project.directory / "project.json"))
        ran = [r.module_id for r in reports]
        manifests = sorted((registry.get(m) for m in (*ran, *pipeline.skipped)), key=lambda m: _delivery(m, language))
        _deliver(target, build, manifests, language)
        write_json(internal / RECORD, dict(language=language, project=project.id, modules=[m.id for m in manifests]))
        _write_brief(project, number, internal)
        _hold_council(project, number, internal, language)
        status = _summary(target, number, project, manifests, language, earlier[-1] if earlier else None, build)
    except BaseException:
        shutil.rmtree(target, ignore_errors=True)
        raise
    return Simulation(number, target, reports, status)


def refresh(project, registry, number, root=None):
    """Bring one simulation up to date after its debate: council record, state and summary."""
    container = Path(root) if root else default_root()
    earlier = of_project(container, project.id)
    target = container / f"sim-{number:03d}"
    record = target / INTERNAL / RECORD
    if target not in earlier:
        raise CouncilError(f"simulation {number:03d} cannot be updated: it is not a simulation of {project.id}")
    data, position = read_json(record), earlier.index(target)
    internal = target / INTERNAL
    manifests = [registry.get(name) for name in data["modules"]]
    _hold_council(project, number, internal, data["language"])
    return _summary(target, number, project, manifests, data["language"],
                    earlier[position - 1] if position else None, internal / "build")
