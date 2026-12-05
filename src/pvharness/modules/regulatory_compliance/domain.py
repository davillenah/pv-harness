"""Decides the state of every requirement. Pure functions. No state is a professional approval."""
from dataclasses import dataclass

from pvharness.modules.regulatory_compliance.parameters import STATES

VERIFIED = "verified"
CERTIFICATES = ("iec61215", "iec61730")


@dataclass(frozen=True)
class Evidence:
    """Results of the earlier studies that decide some requirements."""

    dc: dict
    feeder: dict
    wind_module_ok: object
    module_declarations: dict


@dataclass(frozen=True)
class Row:
    table: str
    standard: str
    requirement: str
    compliance: str
    state: str
    note: str
    check: object = None


@dataclass(frozen=True)
class Study:
    rows: tuple

    @property
    def counts(self):
        return {state: sum(row.state == state for row in self.rows) for state in STATES}

    def of(self, table):
        return tuple(row for row in self.rows if row.table == table)

    @property
    def open_rows(self):
        return tuple(row for row in self.rows if row.state in ("conditional", "pending", "fail"))


def checks(evidence):
    dc = evidence.dc
    return {
        "dc_limits": bool(dc["voltages_ok"] and dc["currents_ok"]),
        "dc_cable": bool(dc["drop_ok"] and dc["ampacity_ok"]),
        "ac_feeder": bool(evidence.feeder["coordinated"]),
        "wind_module": bool(evidence.wind_module_ok),
        "module_certificates": all(evidence.module_declarations.get(k) == VERIFIED for k in CERTIFICATES),
    }


def run(parameters, evidence):
    results = checks(evidence)
    rows = []
    for table, requirements in parameters.tables.items():
        for item in requirements:
            passed = item.check is None or results[item.check]
            outcome = item.met if passed else item.unmet
            rows.append(Row(table, item.standard, item.requirement, outcome.compliance, outcome.state, outcome.note,
                            item.check))
    return Study(tuple(rows))
