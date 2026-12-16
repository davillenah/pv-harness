"""Validated activities of the inspection and test plan, each with its criterion and its source."""
from dataclasses import dataclass

from pvharness.core.errors import ParameterError
from pvharness.core.parameters import ParameterReader

SCOPES = ("modules", "strings", "inverters", "system")
POINTS = ("H", "W", "R")  # hold, witness, review of records


@dataclass(frozen=True)
class Activity:
    stage: str
    activity: str
    criterion: str
    reference: str
    point: str
    scope: str
    record: str
    source: str


def _activity(reader):
    scope, point = reader.text("applies_to"), reader.text("point")
    if scope not in SCOPES:
        raise ParameterError(f"{reader._where('applies_to')}: one of {', '.join(SCOPES)}")
    if point not in POINTS:
        raise ParameterError(f"{reader._where('point')}: one of {', '.join(POINTS)} (hold, witness, review)")
    source = str(reader.raw("source", "")).strip()
    if not source:
        raise ParameterError(f"{reader._where('source')}: say where the criterion comes from")
    return Activity(reader.text("stage"), reader.text("activity"), reader.text("criterion"), reader.text("reference"),
                    point, scope, reader.text("record"), source)


def parse(raw):
    items = ParameterReader(raw, "inspection-test-plan").raw("activities")
    if not isinstance(items, list) or not items:
        raise ParameterError("inspection-test-plan.activities: a list with at least one activity")
    return tuple(_activity(ParameterReader(item, f"inspection-test-plan.activities[{i}]")) for i, item in enumerate(items))
