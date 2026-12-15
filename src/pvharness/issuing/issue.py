"""Issue of a delivery project: one folder per revision under the deliverables folder of the job.

    <job>/<deliverables>/Rev_<rev>_<date>/
        <tender>/      specifications, memos, drawings, quotation (client copy), schedule, addenda, circulars
        <reference>/   photos and client drawings, as received
        <internal>/    the complete quotation sheet

The client code is added here, never in the editable tree: in file names, in the headers and footers of the Word
documents and in the references the project declares. No Markdown file or script leaves. An existing folder of the
same revision is updated, whatever its date. The issue refuses a project whose status is still a draft unless it
is asked for a preliminary issue (rule 21: the delivery auditor and the user approve before a real issue).
"""
import datetime
import shutil
import tempfile
from dataclasses import dataclass, field
from pathlib import Path

from pvharness.core import editables
from pvharness.core.errors import ProjectError
from pvharness.core.storage import read_json
from pvharness.issuing import office, quotation, word

LEFT_OUT = (".md", ".py", ".ps1", ".bat", ".json", ".log", ".ztr-directory")
DRAWING_TYPES = (".pdf", ".dwg")


@dataclass
class Issue:
    folder: Path
    documents: list = field(default_factory=list)
    pdfs: list = field(default_factory=list)
    drawings: list = field(default_factory=list)
    quotation: list = field(default_factory=list)
    reference: list = field(default_factory=list)
    datasheets: list = field(default_factory=list)
    warnings: list = field(default_factory=list)


def job_root(project):
    """The job folder: the parent of the editable tree."""
    if not project.editables:
        raise ProjectError("the project declares no 'editables' tree: see docs/delivery-layout.md")
    return project.editables.root.parent


def revision_folder(deliverables, revision, pattern, today):
    """The folder of a revision: the one already issued with that number, or a new one dated today."""
    prefix = pattern.split("{date}")[0].format(rev=revision)
    earlier = sorted(p for p in deliverables.glob(prefix + "*") if p.is_dir())
    return earlier[0] if earlier else deliverables / pattern.format(rev=revision, date=today.isoformat())


def check_state(project, preliminary):
    path = project.build_path / "status.json"
    if not path.is_file():
        raise ProjectError(f"{path}: run the project before issuing it")
    status = read_json(path)
    if status["state"] == "draft" and not preliminary:
        count = sum(len(m) for m in status["blockers"].values())
        raise ProjectError(f"the project is still a draft ({count} open matters, see 'harness.py status'): "
                           "issue it only when the delivery auditor and the user approve, or use --preliminary")
    return status["state"]


def editor_folders(root, words):
    """Folders of the editable tree that hold a document project, the specification first."""
    found = []
    for kind in ("specification", "memo"):
        category = root / words["folders"][kind]
        if not category.is_dir():
            continue
        candidates = [category] + sorted(p for p in category.iterdir() if p.is_dir())
        found += [(kind, p) for p in candidates if (p / ".ztr-directory").is_file()]
    return found


def _prefixed(code, path):
    return f"{code}-{path.name}"


def copy_drawings(root, words, code, destination):
    source = root.parent / words["issue"]["drawings"]
    written = []
    if not source.is_dir():
        return written
    for path in sorted(source.iterdir()):
        if path.is_file() and path.suffix.lower() in DRAWING_TYPES:
            target = destination / _prefixed(code, path)
            shutil.copyfile(path, target)
            written.append(target)
    return written


def copy_reference(job, words, destination):
    issue = words["issue"]
    written = []
    for name in issue["reference_sources"]:
        source = job / issue["inputs"] / name
        if source.is_dir():
            shutil.copytree(source, destination / name, dirs_exist_ok=True,
                            ignore=shutil.ignore_patterns(".*", "*.FCStd"))
            written.append(destination / name)
    return written


def issue_quotation(root, settings, code, tender, internal, use_office, build_path):
    rules = settings.get("quotation")
    if not rules:
        return [], []
    source = root / rules["sheet"]
    if not source.is_file():
        raise ProjectError(f"project.issue.quotation.sheet: {source} does not exist")
    name = f"{code}-{source.name}"
    complete, client = internal / name, tender / name
    shutil.copyfile(source, complete)
    notes = []
    lists = quotation.from_build(build_path) if rules.get("fill_from_lists") else None
    if rules.get("fill_from_lists") and lists is None:
        notes.append("quotation: the project produced no lists; the quantities of the sheet were kept")
    if lists and not use_office:
        notes.append(f"{complete.name}: Excel not available, the quantities of the lists were not written")
    elif lists:
        found, changes = office.fill_quantities(complete, rules, lists.quantities, quotation.pattern(rules))
        notes += quotation.report(lists, found, changes)
    shutil.copyfile(complete, client)
    if not use_office:
        return [complete, client], notes + [f"{client.name}: Excel not available, the client copy still has every quantity"]
    office.blank_quantities(client, rules)
    return [complete, client], notes


def forbidden(folder):
    """Files that must never leave in an issue."""
    return [p for p in Path(folder).rglob("*") if p.is_file() and (p.suffix.lower() in LEFT_OUT or p.name.startswith("."))]


DATASHEET_TYPES = (".pdf",)


def copy_datasheets(job, words, destination):
    """The datasheets of the main equipment the user keeps in the input folder, issued as an annex of the memos."""
    issue = words["issue"]
    source = job / issue["inputs"] / issue["datasheets"]
    found = sorted(p for p in source.iterdir() if p.is_file() and p.suffix.lower() in DATASHEET_TYPES) \
        if source.is_dir() else []
    if not found:
        return []
    annex = destination / issue["datasheet_annex"]
    annex.mkdir(parents=True, exist_ok=True)
    written = []
    for path in found:
        shutil.copyfile(path, annex / path.name)
        written.append(annex / path.name)
    return written


def issue_documents(done, root, job, words, settings, values, tender, use_office):
    """Word (and PDF) of every editable document, with the datasheet annex of the memos."""
    names = words["issue"]
    with tempfile.TemporaryDirectory() as work:
        for kind, source in editor_folders(root, words):
            destination = tender / names["tender_folders"][kind]
            done.documents.append(word.export(source, destination, values, words, settings, work))
    done.datasheets = copy_datasheets(job, words, tender / names["tender_folders"]["memo"])
    if not done.datasheets:
        done.warnings.append("no datasheet (PDF) in the datasheets folder of the input information: the memos are "
                             "issued without that annex")
    if use_office:
        office.to_pdf(done.documents)
        done.pdfs = [d.with_suffix(".pdf") for d in done.documents if d.with_suffix(".pdf").is_file()]
    else:
        done.warnings.append("Word not available: the documents were issued without PDF")


def run(project, code=None, revision="0", preliminary=False, use_office=None, today=None, only=None):
    """Issue the job of ``project``; returns an Issue with what was written."""
    words = editables.layout(project.language)
    settings = project.issue
    code = code or words["issue"]["placeholder_code"]
    check_state(project, preliminary)
    job = job_root(project)
    root = project.editables.root
    names = words["issue"]
    folder = revision_folder(job / words["tree"][-1], revision, names["folder"], today or datetime.date.today())
    tender = folder / names["tender"]
    for name in names["tender_folders"].values():
        (tender / name).mkdir(parents=True, exist_ok=True)
    reference, internal = folder / names["reference"], folder / names["internal"]
    reference.mkdir(parents=True, exist_ok=True)
    internal.mkdir(parents=True, exist_ok=True)
    use_office = office.available() if use_office is None else use_office
    only = set(only or ("documents", "drawings", "quotation", "reference"))
    done = Issue(folder)
    values = {"code": code, "task": code.split("-")[0]}
    if "documents" in only:
        issue_documents(done, root, job, words, settings, values, tender, use_office)
    if "drawings" in only:
        done.drawings = copy_drawings(root, words, code, tender / names["tender_folders"]["drawings"])
        if not done.drawings:
            done.warnings.append("no drawing (PDF or DWG) in the drawings folder of the editable tree")
    if "quotation" in only:
        done.quotation, notes = issue_quotation(root, settings, code, tender / names["tender_folders"]["quotation"],
                                                internal, use_office, project.build_path)
        done.warnings += notes
    if "reference" in only:
        done.reference = copy_reference(job, words, reference)
    leaked = forbidden(folder)
    if leaked:
        raise ProjectError("an issue holds no Markdown, script or configuration file: " + ", ".join(str(p) for p in leaked))
    return done
