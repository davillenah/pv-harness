"""Wording of the consolidated report and the conditions that keep each pending item open."""
from dataclasses import dataclass

from pvharness.core.errors import ParameterError
from pvharness.core.parameters import ParameterReader

CONDITIONS = ("wind_module_fails", "module_not_verified", "economics_missing")


@dataclass(frozen=True)
class Pending:
    text: str
    when: object


@dataclass(frozen=True)
class Parameters:
    pending: tuple
    sequence: tuple
    text: dict


def _pending(item):
    data = item.data
    when = data.get("when")
    if when is not None and when not in CONDITIONS:
        raise ParameterError(f"consolidated-report.pending: unknown condition {when!r}; available: {CONDITIONS}")
    return Pending(item.text("text"), when)


def parse(raw):
    root = ParameterReader(raw, "consolidated-report")
    return Parameters(tuple(_pending(item) for item in root.items("pending")),
                      tuple(tuple(step) for step in root.raw("sequence")), root.section("output_text").data)
