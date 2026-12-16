"""Command line interface."""
import argparse
import json
import datetime
import sys
from pathlib import Path

from pvharness.contracts.envelope import load_envelope
from pvharness.core.council import DECISIONS, Council
from pvharness.core.errors import ContractError, HarnessError, KnowledgeError, ProjectError
from pvharness.core.handover import write_handover
from pvharness.core.language import DEFAULT, LANGUAGES
from pvharness.core import graph, migration, questionnaire, scaffold
from pvharness.core.pipeline import STATUS_FILE, Pipeline
from pvharness.core.project import add_import
from pvharness.core.show import SUBJECTS, read as read_subject
from pvharness.core.project import ON_GRID, SYSTEM_TYPES, Project
from pvharness.core.registry import Registry
from pvharness.core.schema import infer
from pvharness.core.services import OfflineTransport
from pvharness.core.simulation import latest_number, refresh, revise, simulate
from pvharness.core.storage import read_json, read_text, write_json
from pvharness.knowledge.library import FOLDER as LIBRARY_FOLDER
from pvharness.knowledge.library import BLOCK_PAGES, Library
from pvharness.knowledge.standards import Standards
from pvharness.knowledge.repository import (DEFAULT_THEME, SCOPES, SOURCE_TYPES, STATUSES, ResearchFolder, expert_notes, find,
                                            open_base, scoped)

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_KNOWLEDGE = ROOT / "knowledge" / "research"  # a folder: one file per theme
PROFILES = ROOT / "handoffs"
INPUT_SCHEMAS = ROOT / "schemas" / "inputs"
WORDING_MODEL = ROOT / "examples" / "ground-mounted"  # the wording of new inputs comes from this example
LIBRARY = ROOT / LIBRARY_FOLDER
STANDARDS = ROOT / "knowledge" / "standards"


def _add_issue(commands):
    layout = commands.add_parser("layout", help="create the folder tree of a delivery job (editables, deliverables)")
    layout.add_argument("job", help="job folder")
    layout.add_argument("--lang", default=DEFAULT, choices=sorted(LANGUAGES))
    issue = commands.add_parser("issue", help="issue a revision of the job to the client (Word, PDF, drawings, quotation)")
    issue.add_argument("project", help="photovoltaic project directory, already run, with an 'editables' tree")
    issue.add_argument("--code", help="client code TASK-LOCATION-SO; default: the placeholder of the language")
    issue.add_argument("--rev", default="0", help="revision number")
    issue.add_argument("--preliminary", action="store_true", help="issue a project whose status is still a draft")
    issue.add_argument("--only", nargs="+", choices=("documents", "drawings", "quotation", "reference"))
    issue.add_argument("--no-office", action="store_true", help="do not use Word or Excel (no PDF, quotation not blanked)")
    issue.add_argument("--job", help="job folder given by the caller; default: the parent of the project's 'editables' root")


def _at_job(project, job, language):
    """The project with the editable tree of the job folder the caller gave (``--job``), or as it is."""
    if not job:
        return project
    from dataclasses import replace
    from pvharness.core import editables
    return replace(project, editables=editables.for_job(project.editables, job, language or project.language))


def _layout(arguments):
    from pvharness.core import editables
    created = editables.scaffold(arguments.job, arguments.lang)
    print(f"created {len(created)} folders and files in {arguments.job}")


def _issue(arguments):
    from pvharness.issuing import issue
    project = _at_job(Project.load(arguments.project), arguments.job, None)
    done = issue.run(project, arguments.code, arguments.rev, arguments.preliminary,
                     False if arguments.no_office else None, only=arguments.only)
    print(f"issue: {done.folder}")
    print(f"  documents {len(done.documents)} Word, {len(done.pdfs)} PDF; drawings {len(done.drawings)}; "
          f"quotation {len(done.quotation)}; datasheets {len(done.datasheets)}; reference {len(done.reference)} folders")
    for warning in done.warnings:
        print("  WARNING: " + warning)


def _add_library(commands):
    library = commands.add_parser("library", help="private standards and documents the experts learn from")
    library.add_argument("--root", default=str(LIBRARY))
    steps = library.add_subparsers(dest="action")
    done = steps.add_parser("done", help="record that an expert studied a document")
    done.add_argument("document")
    done.add_argument("--by", required=True)
    reference = steps.add_parser("reference", help="keep a document only to be consulted, never studied")
    reference.add_argument("document")
    reference.add_argument("--reason", required=True)
    split = steps.add_parser("split", help="write the text of a document in blocks of pages")
    split.add_argument("document")
    split.add_argument("--pages", type=int, default=BLOCK_PAGES)


def _add_standards(commands):
    standards = commands.add_parser("standards", help="data extracted from published standards")
    steps = standards.add_subparsers(dest="action")
    find = steps.add_parser("search", help="tables whose title or keywords contain every word")
    find.add_argument("words", nargs="+")
    show = steps.add_parser("show", help="print one table as JSON")
    show.add_argument("standard")
    show.add_argument("table")


def _add_council(commands):
    council = commands.add_parser("council", help="debate and decision of the design of a project")
    council.add_argument("project", help="project directory")
    steps = council.add_subparsers(dest="action")
    steps.add_parser("propose", help="record the proposal of the council").add_argument("file")
    decide = steps.add_parser("decide", help="record the decision of the user")
    decide.add_argument("decision", choices=DECISIONS)
    decide.add_argument("--reason", default="")


def _add_questionnaire(commands):
    form = commands.add_parser("questionnaire", help="questions of the council, answered in a form inside the project")
    form.add_argument("project", help="project directory")
    steps = form.add_subparsers(dest="action", required=True)
    steps.add_parser("add", help="record the questions of the council").add_argument("file")
    applying = steps.add_parser("apply", help="copy the saved answers into the inputs")
    applying.add_argument("--answers", help="file with the answers to save first (given by whoever collected them)")
    steps.add_parser("status", help="count the questions still open")
    steps.add_parser("inputs", help="ask every data value of the inputs in the form; known values come filled in, "
                                    "studies this installation leaves out come as N/A")


def _add_project_files(commands):
    migrate = commands.add_parser("migrate", help="bring an old project up to date: hidden folder and composite modules")
    migrate.add_argument("project", help="project directory")
    migrate.add_argument("--wording", action="store_true", help="also fill the blank wording from the example of the harness")
    showing = commands.add_parser("show", help="print, as JSON, what this harness knows about a project (read-only)")
    showing.add_argument("project", help="project directory")
    showing.add_argument("what", choices=SUBJECTS)
    imported = commands.add_parser("import", help="list an envelope from another discipline under the imports of this project")
    imported.add_argument("project", help="project directory")
    imported.add_argument("envelope", help="envelope file to list")
    handoff = commands.add_parser("handoff", help="write the design data requested by another harness")
    handoff.add_argument("project", help="project directory, already run")
    handoff.add_argument("--profile", required=True, help="name of a file in handoffs/")
    handoff.add_argument("--allow-synthetic", action="store_true",
                         help="hand over invented data too (only for a project declared fictitious by the coordinator)")
    new = commands.add_parser("new", help="create a blank project with every datum to be filled in")
    new.add_argument("directory")
    new.add_argument("--from", dest="source", help="existing project whose modules and wording are kept")
    new.add_argument("--system", default=ON_GRID, choices=SYSTEM_TYPES, help="without --from")


def _add_knowledge(commands):
    knowledge = commands.add_parser("knowledge", help="research knowledge base")
    knowledge.add_argument("--file", default=str(DEFAULT_KNOWLEDGE))
    actions = knowledge.add_subparsers(dest="action", required=True)
    search = actions.add_parser("search", help="entries that contain every word, optionally filtered")
    search.add_argument("query")
    search.add_argument("--scope", choices=SCOPES, default="research", help="the research, the experts' notes or both")
    search.add_argument("--status", choices=STATUSES)
    search.add_argument("--theme", help="file of the research folder, or of the experts' notes")
    gaps = actions.add_parser("gaps", help="questions without a verified answer (not_found), by theme")
    gaps.add_argument("--scope", choices=SCOPES, default="research")
    check = actions.add_parser("check", help="is this question already answered, in these or other words?")
    check.add_argument("question")
    check.add_argument("--concept", action="append", default=[], help="key concept of the question (repeat)")
    actions.add_parser("list", help="every stored question: read it before researching")
    actions.add_parser("import", help="add a JSON list of research results").add_argument("results")
    add = actions.add_parser("add")
    for name in ("topic", "question", "finding"):
        add.add_argument(f"--{name}", required=True)
    add.add_argument("--status", required=True, choices=STATUSES)
    add.add_argument("--source", action="append", default=[])
    add.add_argument("--theme", default=DEFAULT_THEME, help="file of the research folder that keeps the result")
    add.add_argument("--source-type", choices=SOURCE_TYPES, default="", help="kind of the main source")
    add.add_argument("--concept", action="append", default=[], help="key concept of the question (repeat)")
    add.add_argument("--query", default="", help="the search that was made")
    add.add_argument("--reviewed", type=int, default=0, help="how many sources were reviewed")


def build_parser():
    parser = argparse.ArgumentParser(prog="pvharness", description="PV engineering harness")
    commands = parser.add_subparsers(dest="command", required=True)
    listing = commands.add_parser("modules", help="list the available modules")
    listing.add_argument("--graph", action="store_true", help="in execution order, with maturity and dependencies")
    run = commands.add_parser("run", help="run every module of a project")
    run.add_argument("project", help="project directory")
    run.add_argument("--no-figures", action="store_true")
    run.add_argument("--offline", action="store_true", help="use only cached external data")
    run.add_argument("--all", action="store_true", help="calculate every module again, even the unchanged ones")
    run.add_argument("--lang", default=DEFAULT, choices=sorted(LANGUAGES), help="report language")
    run.add_argument("--job", help="job folder given by the caller: the memos are written in its editable tree")
    _add_project_files(commands)
    simulation = commands.add_parser("simulate", help="run the design, in the language the user chose, into the next numbered simulation folder")
    simulation.add_argument("project", help="project directory")
    simulation.add_argument("--no-figures", action="store_true")
    simulation.add_argument("--offline", action="store_true", help="use only cached external data")
    simulation.add_argument("--revise", type=int, metavar="NNN",
                            help="run the design again inside this existing simulation instead of creating a new one")
    simulation.add_argument("--lang", nargs="+", choices=sorted(LANGUAGES), default=None,
                            help="language(s) to produce; default: the project language (project.json \"language\", else es)")
    simulation.add_argument("--reason", default="", help="why the simulation is revised (with --revise)")
    status = commands.add_parser("status", help="tell whether the documents of a project may be issued")
    status.add_argument("project", help="project directory, already run")
    missing = commands.add_parser("missing", help="list the input values of a project that are still empty")
    missing.add_argument("project", help="project directory")
    schemas = commands.add_parser("schemas", help="regenerate the input schemas from a project")
    schemas.add_argument("project", help="project directory")
    check = commands.add_parser("validate", help="validate an exchange envelope or exchange file")
    check.add_argument("file")
    _add_issue(commands)
    _add_library(commands)
    _add_standards(commands)
    for add_commands in (_add_council, _add_questionnaire):
        add_commands(commands)
    _add_knowledge(commands)
    return parser


def _modules(arguments):
    registry = Registry.discover()
    if arguments.graph:
        print("\n".join(graph.lines([registry.get(module_id) for module_id in registry.ids()])))
        return
    for module_id in registry.ids():
        manifest = registry.get(module_id)
        print(f"{manifest.id} {manifest.version} - {manifest.title}")


def _run(arguments):
    project = _at_job(Project.load(arguments.project), arguments.job, arguments.lang)
    registry = Registry.discover(*project.plugin_directories)
    transport = OfflineTransport() if arguments.offline else None
    pipeline = Pipeline(project, registry, draw_figures=not arguments.no_figures, transport=transport,
                        report_language=arguments.lang, force=arguments.all)
    _show(project, pipeline, pipeline.run())


def _show(project, pipeline, reports):
    for report in reports:
        state = "unchanged" if report.module_id in pipeline.reused else "calculated"
        print(f"[ok] {report.module_id}: {len(report.envelope.outputs)} outputs ({state})")
        if report.changed:
            print("     changed since last run: " + ", ".join(report.changed))
        for warning in report.warnings:
            print("     WARNING: " + warning)
        for path in report.published:
            print(f"     published: {path}")
    for module_id, reason in pipeline.skipped.items():
        print(f"[skipped] {module_id}: {reason}")
    print(f"Build directory: {project.build_path}")


def _migrate(arguments):
    directory = Path(arguments.project)
    moved = migration.migrate(directory) if Project.has_visible_document(directory) else []
    merged = migration.merge_composites(directory)
    worded = migration.fill_new_wording(directory, WORDING_MODEL) if arguments.wording else {}
    if not moved and not merged and not worded:
        raise ProjectError(f"{directory}: the project is up to date; there is nothing to migrate")
    if moved:
        print("moved into the hidden folder: " + ", ".join(moved))
    if merged:
        print("merged into composite modules: " + ", ".join(merged))
    for path, count in worded.items():
        print(f"wording of {path} taken from the example: {count} texts")


def _show_subject(arguments):
    print(json.dumps(read_subject(arguments.what, arguments.project), ensure_ascii=False, indent=1))


def _import(arguments):
    print("imported" if add_import(arguments.project, arguments.envelope) else "already imported")


def _handoff(arguments):
    project = Project.load(arguments.project)
    profile = PROFILES / f"{arguments.profile}.json"
    if not profile.is_file():
        offered = ", ".join(sorted(p.stem for p in PROFILES.glob("*.json"))) or "none"
        raise ProjectError(f"no handoff profile named {arguments.profile!r}; available: {offered}")
    print(f"written: {write_handover(project, profile, arguments.allow_synthetic)}")


def _new(arguments):
    if arguments.source:
        count = scaffold.from_project(arguments.directory, arguments.source)
    else:
        registry = Registry.discover()
        modules = [m for m in registry.ids()
                   if not registry.get(m).systems or arguments.system in registry.get(m).systems]
        count = scaffold.from_schemas(arguments.directory, INPUT_SCHEMAS, modules, arguments.system)
    print(f"created {arguments.directory}: {count} values to fill in, listed in {scaffold.PENDING_FILE}")


def _missing(arguments):
    """Every empty input value at once, by module: a run stops at the first one it meets. Some may be derived by the design."""
    project = Project.load(arguments.project)
    total = 0
    for module_id in project.modules:
        file = Project.inputs_file(project.directory, module_id)
        if not file.is_file():
            continue
        empty = scaffold.pending(read_json(file), module_id)
        total += len(empty)
        if empty:
            print(f"{module_id}: {len(empty)}")
            for path in empty:
                print(f"  {path}")
    print(f"{total} empty values")


def _simulate(arguments):
    project = Project.load(arguments.project)
    registry = Registry.discover(*project.plugin_directories)
    transport = OfflineTransport() if arguments.offline else None
    if arguments.revise:
        done = revise(project, registry, arguments.revise, arguments.reason, not arguments.no_figures, transport,
                       languages=arguments.lang)
    else:
        if arguments.reason:
            raise ProjectError("--reason is only used with --revise")
        done = simulate(project, registry, not arguments.no_figures, transport, languages=arguments.lang)
    for report in done.reports:
        for warning in report.warnings:
            print(f"WARNING {report.module_id}: {warning}")
    print(f"simulation {done.number:03d} ({done.status['state']}): {done.directory}")


def _record_council(arguments, project, council, number):
    if arguments.action == "propose":
        entry = council.propose(project.system_type, number, read_text(Path(arguments.file)),
                                datetime.date.today().isoformat())
        print(f"proposal {entry['id']} of simulation {number:03d} recorded: waiting for the decision of the user")
        for warning in entry["warnings"]:
            print(f"WARNING: {warning}")
    else:
        entry = council.decide(project.system_type, number, arguments.decision, arguments.reason)
        print(f"proposal {entry['id']} {entry['status']}")
    refresh(project, Registry.discover(), number)


def _council(arguments):
    project = Project.load(arguments.project)
    council, number = Council(project.directory), latest_number(project)
    if arguments.action:
        if not number:
            raise ProjectError("simulate the project before the debate")
        _record_council(arguments, project, council, number)
        return
    print(f"simulation {number:03d}: {council.state(project.system_type, number)}")
    print(f"demands in force: {len(council.demands_in_force(project.system_type))}")
    for entry in council.proposals():
        print(f"  {entry['id']} [{entry['status']}] {entry['system_type']}, sim-{entry['simulation']:03d}")


def _questionnaire(arguments):
    project = Project.load(arguments.project)
    folder = project.directory
    if arguments.action == "add":
        print("recorded: " + ", ".join(questionnaire.add(folder, read_json(arguments.file))))
    elif arguments.action == "apply":
        print(f"applied {len(questionnaire.apply(folder, read_json(arguments.answers) if arguments.answers else None))} answers; run the project again")
    elif arguments.action == "inputs":
        registry = Registry.discover(*project.plugin_directories)
        schemas = {m: read_json(INPUT_SCHEMAS / f"{m}.schema.json") if (INPUT_SCHEMAS / f"{m}.schema.json").is_file() else None
                   for m in project.modules}
        others = [m for m in registry.ids() if m not in project.modules
                  and (not registry.get(m).systems or project.system_type in registry.get(m).systems)]
        total, known, blank = questionnaire.input_form(folder, project.modules, schemas, others)
        print(f"{total} questions: {known} known, {blank} blank, {len(others)} studies not applicable (N/A)")
    else:
        counts = questionnaire.counts(folder)
        print(f"open {counts[questionnaire.OPEN]}, applied {counts[questionnaire.APPLIED_STATUS]}")


def _status(arguments):
    path = Project.load(arguments.project).build_path / STATUS_FILE
    if not path.is_file():
        raise ProjectError(f"{path}: run the project first")
    status = read_json(path)
    print(f"state: {status['state']}")
    for module_id, matters in status["blockers"].items():
        print(f"  {module_id}: {len(matters)} open")
        for matter in matters:
            print(f"    - {matter}")


def _schemas(arguments):
    project = Project.load(arguments.project)
    held = [m for m in project.modules if project.inputs_path(m).is_file()]  # a module left out has no inputs
    for module_id in held:
        schema = infer(read_json(project.inputs_path(module_id)))
        write_json(INPUT_SCHEMAS / f"{module_id}.schema.json", dict(title=f"Inputs of {module_id}", **schema))
    print(f"written: {len(held)} schemas in {INPUT_SCHEMAS}")


def _validate(arguments):
    data = read_json(arguments.file)
    if not isinstance(data, dict):
        raise ContractError(f"{arguments.file}: give an envelope or an exchange file (a JSON object)")
    items = data.get("modules", [data])
    if not isinstance(items, list):
        raise ContractError(f"{arguments.file}: modules must be a list of envelopes")
    envelopes = [load_envelope(item) for item in items]
    print(f"valid: {len(envelopes)} envelope(s)")


def _library(arguments):
    library = Library(arguments.root)
    if arguments.action == "done":
        library.mark_studied(arguments.document, arguments.by)
        print(f"studied: {arguments.document} ({arguments.by})")
        return
    if arguments.action == "reference":
        library.mark_reference(arguments.document, arguments.reason)
        print(f"reference only: {arguments.document}")
        return
    if arguments.action == "split":
        blocks = library.split(arguments.document, arguments.pages)
        for path in blocks:
            print(path)
        print(f"{len(blocks)} blocks")
        return
    library.prepare()
    documents = library.documents()
    for document in documents:
        print(f"[{document.status}] {document.path} {', '.join(document.experts)}".rstrip())
    pending = sum(d.status not in ("studied", "reference") for d in documents)
    print(f"{len(documents)} documents, {pending} to study, in {library.root}")


def _standards(arguments):
    standards = Standards(STANDARDS)
    if arguments.action == "show":
        print(json.dumps(standards.table(arguments.standard, arguments.table), ensure_ascii=False, indent=1))
        return
    for name, table in standards.search(arguments.words if arguments.action == "search" else []):
        pages = ", ".join(map(str, table["source"]["pages"]))
        print(f"{name} {table['id']}: {table['title']} (p. {pages})")


def _results(file):
    """The research results of a file: a list of objects."""
    data = read_json(file)
    if not isinstance(data, list):
        raise KnowledgeError(f"{file}: give a list of results")
    return data


def _knowledge(arguments):
    base = open_base(arguments.file)
    if arguments.action == "check":
        similar = base.similar(arguments.question, arguments.concept)
        for entry in similar:
            print(f"answered: {entry.id} [{entry.status}] {entry.question}")
        print("" if similar else "not answered: research it")
        return
    if arguments.action in ("search", "gaps"):
        pairs = scoped(arguments.scope, arguments.file, DEFAULT_KNOWLEDGE.parent / "experts")
        if arguments.action == "gaps":
            for theme, entry in find(pairs, status="not_found"):
                print(f"{theme}: {entry.id} {entry.topic}: {entry.question}")
            return
        for theme, entry in find(pairs, arguments.query, arguments.status, arguments.theme):
            print(f"{entry.id} [{entry.status}] ({theme}) {entry.question}\n    {entry.finding}")
            for source in entry.sources:
                print(f"    {source}")
    elif arguments.action == "list":
        for entry in base.entries:
            print(f"{entry.id} [{entry.status}] {entry.topic}: {entry.question}")
        print(f"{len(base.entries)} stored")
    elif arguments.action == "import":
        target = Path(arguments.file).resolve()
        shared = [DEFAULT_KNOWLEDGE, *expert_notes(DEFAULT_KNOWLEDGE.parent / "experts")]
        shared += Library(LIBRARY).memory_files()
        others = [open_base(p) for p in shared if p.resolve() != target]
        added, rejected = base.add_many(datetime.date.today().isoformat(), _results(arguments.results), others)
        for question, reason in rejected:
            print(f"rejected: {question} ({reason})")
        print(f"added {len(added)}, rejected {len(rejected)}")
    else:
        theme = {"theme": arguments.theme} if isinstance(base, ResearchFolder) else {}
        optional = dict(source_type=arguments.source_type, concepts=tuple(arguments.concept), query=arguments.query,
                        reviewed=arguments.reviewed)
        entry = base.add(datetime.date.today().isoformat(), arguments.topic, arguments.question,
                         arguments.finding, arguments.status, arguments.source, **theme, **optional)
        print(f"saved {entry.id}")


HANDLERS = {"modules": _modules, "run": _run, "handoff": _handoff, "import": _import, "show": _show_subject, "new": _new, "simulate": _simulate, "status": _status, "missing": _missing,
            "schemas": _schemas, "validate": _validate, "library": _library, "standards": _standards, "knowledge": _knowledge,
            "council": _council, "questionnaire": _questionnaire, "migrate": _migrate,
            "layout": _layout, "issue": _issue}


def main(argv=None):
    arguments = build_parser().parse_args(argv)
    try:
        HANDLERS[arguments.command](arguments)
    except HarnessError as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    except OSError as error:  # a file that cannot be written, a read-only folder, a name that is not allowed
        print(f"error: {error.strerror or error}: {error.filename}", file=sys.stderr)
        return 1
    return 0
