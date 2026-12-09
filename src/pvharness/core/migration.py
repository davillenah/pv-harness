"""Move a project laid out the old way (project file, inputs and questionnaire data in view) into the hidden folder."""
import shutil
from pathlib import Path

from pvharness.core.errors import ProjectError
from pvharness.core.hidden import ensure_internal
from pvharness.core.project import PROJECT_FILE, Project
from pvharness.core.questionnaire import FOLDER

MOVED = (PROJECT_FILE, "inputs", "pending-data.md")
OLD_FORMS = ("cuestionario.html", "questionnaire.html")  # forms this harness drew before the coordinator did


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
