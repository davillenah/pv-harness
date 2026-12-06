"""Currents, protection and cable between the battery bank, the inverter and the charge controller. Pure."""
from dataclasses import dataclass

from pvharness.core.errors import SelectionError


@dataclass(frozen=True)
class Study:
    discharge_a: float
    controller_a: float
    protection_a: float
    section_mm2: float
    ampacity_a: float
    drop_pct: float
    cable_ok: bool


def run(p, inverter_kw, dc_kwp):
    """The discharge current is taken at the lowest voltage of the bank, the controller current at the nominal one."""
    discharge = inverter_kw * 1000 / (p.inverter_efficiency * p.minimum_voltage_v)
    controller = dc_kwp * 1000 / p.nominal_voltage_v * p.controller_margin
    design = max(discharge, controller)
    protection = next((r for r in p.ratings_a if r >= design * p.protection_margin), None)
    if protection is None:
        raise SelectionError(f"no battery protection rating covers {design * p.protection_margin:.0f} A")

    def drop(cable):
        return 2 * p.length_m * p.resistivity_ohm_mm2_m * design / cable.section_mm2 / p.nominal_voltage_v * 100

    passing = [c for c in p.cables if c.ampacity_a >= protection and drop(c) <= p.max_drop_pct]
    chosen = passing[0] if passing else p.cables[-1]
    return Study(discharge, controller, protection, chosen.section_mm2, chosen.ampacity_a, drop(chosen), bool(passing))
