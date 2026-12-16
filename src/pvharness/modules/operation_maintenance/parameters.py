"""Validated inputs of the operation and maintenance manual: tasks, intervals, effort and spares, with sources."""
from dataclasses import dataclass

from pvharness.core.errors import ParameterError
from pvharness.core.parameters import ParameterReader

SCOPES = ("modules", "strings", "inverters", "system")


@dataclass(frozen=True)
class Task:
    group: str
    task: str
    scope: str
    every_months: float
    hours_per_unit: float
    source: str


@dataclass(frozen=True)
class Spare:
    item: str
    scope: str
    percent: float
    minimum: int
    source: str


@dataclass(frozen=True)
class Parameters:
    tasks: tuple
    spares: tuple


def _scope(reader):
    scope = reader.text("applies_to")
    if scope not in SCOPES:
        raise ParameterError(f"{reader._where('applies_to')}: one of {', '.join(SCOPES)}")
    return scope


def _source(reader):
    source = str(reader.raw("source", "")).strip()
    if not source:
        raise ParameterError(f"{reader._where('source')}: say where the value comes from")
    return source


def _task(reader):
    return Task(reader.text("group"), reader.text("task"), _scope(reader), reader.number("every_months", 0.25, 120),
                reader.number("hours_per_unit", 0, 100), _source(reader))


def _spare(reader):
    return Spare(reader.text("item"), _scope(reader), reader.number("percent", 0, 100),
                 reader.integer("minimum", 0, 1000), _source(reader))


def _list(reader, key, build):
    items = reader.raw(key)
    if not isinstance(items, list):
        raise ParameterError(f"operation-maintenance.{key}: a list")
    return tuple(build(ParameterReader(item, f"operation-maintenance.{key}[{i}]")) for i, item in enumerate(items))


def parse(raw):
    reader = ParameterReader(raw, "operation-maintenance")
    tasks = _list(reader, "tasks", _task)
    if not tasks:
        raise ParameterError("operation-maintenance.tasks: give at least one maintenance task")
    return Parameters(tasks, _list(reader, "spares", _spare))
