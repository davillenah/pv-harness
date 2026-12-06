"""Words of a report that follow from the number of phases, read from the wording files of a module."""
from pathlib import Path

from pvharness.core import language
from pvharness.core.storage import read_json


def by_phases(module_file, phases):
    """Markers for ``phases`` from ``phases.<language>.json`` beside the module."""
    path = Path(module_file).parent / f"phases.{language.current()}.json"
    return read_json(path)[str(phases)]
