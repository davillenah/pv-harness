"""Pure calculation of the maintenance plan: yearly occurrences, effort and spare quantities from the design."""
import math
from dataclasses import dataclass


@dataclass(frozen=True)
class PlannedTask:
    group: str
    task: str
    scope: str
    units: int
    every_months: float
    per_year: float
    hours_per_year: float
    source: str


@dataclass(frozen=True)
class SpareLine:
    item: str
    scope: str
    units: int
    quantity: int
    source: str


@dataclass(frozen=True)
class Study:
    tasks: tuple
    spares: tuple
    annual_hours: float


def units(scope, counts):
    return counts[scope]


def plan(task, counts):
    n, per_year = units(task.scope, counts), 12 / task.every_months
    return PlannedTask(task.group, task.task, task.scope, n, task.every_months, per_year,
                       n * per_year * task.hours_per_unit, task.source)


def spare(item, counts):
    n = units(item.scope, counts)
    return SpareLine(item.item, item.scope, n, max(item.minimum, math.ceil(n * item.percent / 100 - 1e-9)),
                     item.source)


def run(p, counts):
    tasks = tuple(plan(t, counts) for t in p.tasks)
    return Study(tasks, tuple(spare(s, counts) for s in p.spares), sum(t.hours_per_year for t in tasks))
