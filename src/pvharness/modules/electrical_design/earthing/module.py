"""Plugin facade of the earthing and protection against indirect contact."""
from dataclasses import dataclass

from pvharness.contracts.envelope import Output
from pvharness.core.errors import ParameterError
from pvharness.core.module import Module
from pvharness.modules.electrical_design.earthing import checks, domain, families, parameters, record
from pvharness.modules.electrical_design.earthing.presenter import Presenter


@dataclass(frozen=True)
class Results:
    units: int
    study: domain.Study
    dc_rcd_type: object = None  # the type the data sheet of the inverter declares, when it publishes one
    lightning: object = None  # parameters.Lightning with the dimensions of the structure, declared or of the layout


def field_structure(declared, r):
    """Without a declared structure, the structure of the risk is the array field itself: its occupied length, the
    rows times their pitch across, and the height of the high edge of the modules above the ground."""
    if declared is None or declared.length_m is not None:
        return declared
    needed = ("layout.occupied_length", "layout.rows", "layout.row_pitch", "site.mount_height", "layout.high_edge_rise")
    missing = [name for name in needed if r.get(name) is None]
    if missing:
        raise ParameterError("electrical-design.earthing.lightning.structure: declare it, or run the layout that gives "
                             f"{', '.join(missing)}")
    return parameters.with_structure(declared, r["layout.occupied_length"], r["layout.rows"] * r["layout.row_pitch"],
                                     r["site.mount_height"] + r["layout.high_edge_rise"])


class EarthingProtectionModule(Module):
    def parse(self, raw):
        return parameters.parse(raw)

    def compute(self, p, requirements):
        unit = requirements.get("inverter.unit") or {}
        return Results(int(requirements["inverter.units"]), domain.run(p), unit.get("dc_rcd_type"),
                       field_structure(p.lightning, requirements))

    def outputs(self, p, results):
        found = [Output("earthing.system", p.earthing_system, "-", "input"),
                 Output("earthing.family", results.study.family, "-"),
                 Output("protection.rcd_ma", p.rcd_ma, "mA", "input"),
                 Output("protection.touch_voltage", p.touch_voltage_v, "V", "input")]
        if results.study.resistance_limit:  # the resistance criterion belongs to TT only
            found.append(Output("earthing.max_resistance", results.study.max_earth_resistance_ohm, "ohm"))
        return found

    def markers(self, p, results):
        return Presenter(p, results.units, results.study, results.dc_rcd_type).markers()

    def serialize(self, p, results):
        return record.build(p, results.study)

    def blockers(self, p, results):
        return checks.open_matters(p)
