"""The compliance matrix as data: requirements, wording and how each state is decided."""
from dataclasses import dataclass

from pvharness.core.errors import ParameterError
from pvharness.core.parameters import ParameterReader

STATES = ("pass", "conditional", "pending", "information", "fail")
TABLES = ("electrical", "equipment", "structure", "regulatory")
CHECKS = ("dc_limits", "dc_cable", "ac_feeder", "wind_module", "module_certificates")


@dataclass(frozen=True)
class Outcome:
    state: str
    compliance: str
    note: str


@dataclass(frozen=True)
class Requirement:
    standard: str
    requirement: str
    check: object
    met: Outcome
    unmet: object


@dataclass(frozen=True)
class Parameters:
    tables: dict
    verifications: tuple
    sequence: tuple
    text: dict


def _outcome(data, where):
    state = data.get("state")
    if state not in STATES:
        raise ParameterError(f"{where}: state must be one of {STATES}")
    return Outcome(state, data.get("compliance", ""), data.get("note", ""))


def _requirement(reader, where):
    data = reader.data
    check = data.get("check")
    if check is None:
        met, unmet = _outcome(data, where), None
    else:
        if check not in CHECKS:
            raise ParameterError(f"{where}: unknown check {check!r}; available: {CHECKS}")
        met, unmet = _outcome(data.get("met", {}), where), _outcome(data.get("unmet", {}), where)
    return Requirement(reader.text("standard"), data.get("requirement", ""), check, met, unmet)


def parse(raw):
    root = ParameterReader(raw, "regulatory-compliance")
    matrix = root.section("matrix")
    tables = {}
    for name in TABLES:
        rows = matrix.items(name)
        tables[name] = tuple(_requirement(row, f"regulatory-compliance.matrix.{name}[{i}]")
                             for i, row in enumerate(rows))
    verifications = tuple(root.raw("verifications"))
    sequence = tuple(tuple(step) for step in root.raw("sequence"))
    return Parameters(tables, verifications, sequence, root.section("output_text").data)
