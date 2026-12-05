"""What the project still has open and whether the electrical design holds. Pure functions."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Evidence:
    dc: dict
    feeder: dict
    wind_module_ok: object
    module_declarations: dict
    economics_evaluated: bool


@dataclass(frozen=True)
class Study:
    pending: tuple
    electrical_ok: bool
    wind_module_ok: bool


def conditions(evidence):
    declared = evidence.module_declarations
    return {"wind_module_fails": not evidence.wind_module_ok,
            "module_not_verified": any(declared.get(k) != "verified" for k in ("iec61215", "iec61730", "datasheet")),
            "economics_missing": not evidence.economics_evaluated}


def run(parameters, evidence):
    state = conditions(evidence)
    dc = evidence.dc
    electrical = all((dc["voltages_ok"], dc["currents_ok"], dc["drop_ok"], dc["ampacity_ok"],
                      evidence.feeder["coordinated"]))
    pending = tuple(item for item in parameters.pending if item.when is None or state[item.when])
    return Study(pending, bool(electrical), bool(evidence.wind_module_ok))
