"""Bring an old project up to date: hide its project file, inputs and questionnaire data, and merge the input files of
modules that became sections of one composite module (CHG-203)."""
import shutil
from pathlib import Path

from pvharness.core import scaffold
from pvharness.core.errors import ProjectError
from pvharness.core.hidden import INTERNAL, ensure_internal
from pvharness.core.project import PROJECT_FILE, Project
from pvharness.core.questionnaire import FOLDER
from pvharness.core.storage import read_json, write_json

MOVED = (PROJECT_FILE, "inputs", "pending-data.md")
OLD_FORMS = ("cuestionario.html", "questionnaire.html")  # forms this harness drew before the coordinator did
MERGED = {  # composite module -> section -> former module whose input file is that section
    "electrical-design": {"inverter": "inverter-selection", "dc": "dc-design", "earthing": "earthing-protection",
                          "ac": "ac-design"},
    "energy-yield": {"site": "site-losses", "rows": "row-shading", "production": "sizing-production"},
}


def _move(source, target):
    if target.exists():
        raise ProjectError(f"{target} already exists; the project is half migrated, resolve it by hand")
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.move(str(source), str(target))


def migrate(directory):
    """Returns what was moved, as paths relative to the project. Nothing is overwritten and nothing is lost."""
    directory = Path(directory)
    if not Project.has_visible_document(directory):
        raise ProjectError(f"{directory}: no {PROJECT_FILE} in view; there is nothing to migrate")
    hidden, moved = ensure_internal(directory), []
    for name in MOVED:
        if (directory / name).exists():
            _move(directory / name, hidden / name)
            moved.append(name)
    old = directory / FOLDER
    if old.is_dir():
        for item in sorted(old.iterdir()):
            if item.name in OLD_FORMS:
                item.unlink()  # a form is written again at the root of the project
            else:
                _move(item, hidden / FOLDER / item.name)
                moved.append(f"{FOLDER}/{item.name}")
        old.rmdir()
    return moved


def _merge_files(folder, composite, sections):
    """One sectioned file in ``folder`` from the files of the former modules; returns the files merged."""
    found = {section: folder / f"{old}.json" for section, old in sections.items() if (folder / f"{old}.json").is_file()}
    if not found:
        return []
    target = folder / f"{composite}.json"
    if target.exists():
        raise ProjectError(f"{target} already exists next to the files it replaces; resolve it by hand")
    write_json(target, {section: read_json(path) for section, path in found.items()})
    for path in found.values():
        path.unlink()
    return [path.name for path in found.values()]


def _replace_ids(modules, composite, old_ids):
    """The composite takes the place of the first former module; the others are dropped."""
    if not set(old_ids) & set(modules):
        return modules
    place = min(modules.index(m) for m in old_ids if m in modules)
    kept = [m for m in modules if m not in old_ids and m != composite]
    kept.insert(min(place, len(kept)), composite)
    return kept


def _inputs(hidden):
    """The folders of input files of a project: its inputs, their provenance and each language overlay."""
    inputs = hidden / MOVED[1]
    return [inputs, inputs / "provenance"] + sorted(p for p in (inputs / "i18n").glob("*") if p.is_dir())


def merge_composites(directory):
    """Merge the inputs (with their language overlays and provenance) and the module ids of a project into the
    composite modules. Returns what was merged; a project already up to date gives an empty list."""
    hidden = Path(directory) / INTERNAL
    project_file, inputs, merged = hidden / PROJECT_FILE, _inputs(hidden), []
    if not project_file.is_file():
        raise ProjectError(f"{directory}: no {INTERNAL}/{PROJECT_FILE}; there is nothing to merge")
    data = read_json(project_file)
    for composite, sections in MERGED.items():
        for folder in inputs:
            merged += [f"{folder.relative_to(hidden).as_posix()}/{name}" for name in
                       _merge_files(folder, composite, sections)]
        data["modules"] = _replace_ids(list(data.get("modules", [])), composite, sections.values())
    if merged:
        write_json(project_file, data)
    return merged


def fill_new_wording(directory, model):
    """Give the blank wording of each input file, and of its translations, the text of the same module in the project
    ``model`` (an example of the harness). Returns ``{file: texts filled}``."""
    project, model, filled = Project.load(directory), Path(model), {}
    for module_id in project.modules:
        pairs = [(Project.inputs_file(project.directory, module_id), Project.inputs_file(model, module_id))]
        pairs += [(path, Project.translation_file(model, path.parent.name, module_id))
                  for path in Project.translation_files(project.directory) if path.stem == module_id]
        for file, source in pairs:
            if not file.is_file() or not source.is_file():
                continue
            text, count = scaffold.fill_wording(read_json(file), read_json(source))
            if count:
                write_json(file, text)
                filled[file.relative_to(project.directory).as_posix()] = count
    return filled
