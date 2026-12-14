"""Quantities of the bill of materials that fill the quotation sheet.

Each row of the sheet names the item of the lists it prices in a declared column (``BOM 1.01`` in the notes); the
issue writes the quantity the pipeline produced for that item. Items still to be defined are left as they are and
reported, never guessed (rule 22)."""
import re
from dataclasses import dataclass
from pathlib import Path

from pvharness.core.errors import ProjectError
from pvharness.core.storage import read_json

LISTS = "equipment-lists"
DEFAULT_PATTERN = r"BOM\s+([\w.]+)"


@dataclass(frozen=True)
class Plan:
    quantities: dict  # item -> quantity of the pipeline
    pending: tuple  # items still to be defined


def plan(materials):
    """Items of the lists with their quantity; an item without a number does not reach the sheet."""
    quantities, pending = {}, []
    for material in materials:
        item = str(material.get("item") or "")
        if not item:
            continue
        if material["quantity"] is None:
            pending.append(item)
        else:
            quantities[item] = material["quantity"]
    return Plan(quantities, tuple(pending))


def from_build(build_path):
    """The plan of the last run, or None when the project produced no lists."""
    path = Path(build_path) / LISTS / "results.json"
    return plan(read_json(path)["materials"]) if path.is_file() else None


def pattern(rules):
    text = rules.get("items_pattern", DEFAULT_PATTERN)
    try:
        compiled = re.compile(text)
    except re.error as error:
        raise ProjectError(f"project.issue.quotation.items_pattern: {error}") from error
    if compiled.groups != 1:
        raise ProjectError("project.issue.quotation.items_pattern: give one group, the item number")
    return text


def report(plan_, found, changes):
    """Warnings of a fill: items absent from the sheet, items pending and quantities that changed."""
    notes = [f"quotation: item {item} of the lists is not in the sheet" for item in sorted(set(plan_.quantities) - set(found))]
    notes += [f"quotation: item {item} is still to be defined in the lists; its row was left as it was" for item in plan_.pending]
    notes += [f"quotation: row {row}, item {item}: {old or 'blank'} -> {new}" for row, item, old, new in changes]
    return notes
