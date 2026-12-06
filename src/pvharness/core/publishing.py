"""Copies generated results to the documents the project owner reads. Templates are never targets."""
import shutil
from pathlib import Path

from pvharness.core.errors import HarnessError
from pvharness.core.language import DEFAULT


def _target(project, relative, language):
    """Translated documents go to a ``<language>`` folder beside the original ones."""
    path = (project.directory / relative).resolve()
    return path if language == DEFAULT else path.parent / language / path.name


def published_targets(project, module_id, language=DEFAULT):
    """The documents and records a module publishes outside the project build."""
    targets = project.publish.get(module_id) or {}
    return [_target(project, targets[key], language) for key in ("report", "record")
            if key in targets and (key == "report" or language == DEFAULT)]


def publish(project, module_id, build_directory, template, language=DEFAULT):
    """Copy report, record and figures to the paths listed under ``publish`` in project.json."""
    targets = project.publish.get(module_id)
    if not targets:
        return []
    written = []
    for source_name, key in (("report.md", "report"), ("results.json", "record")):
        if key in targets and (key == "report" or language == DEFAULT):
            target = _target(project, targets[key], language)
            if target == Path(template).resolve() or target.name.startswith("Plantilla-"):
                raise HarnessError(f"refusing to publish over a template: {target}")
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(build_directory / source_name, target)
            written.append(target)
    if "assets" in targets:
        destination = _target(project, targets["assets"], language)
        shutil.copytree(build_directory / "assets", destination, dirs_exist_ok=True)
        written.append(destination)
    return written
