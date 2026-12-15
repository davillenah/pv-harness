"""Inverter feeders, protections, metering. Pure functions."""
import math
from dataclasses import dataclass, replace

from pvharness.core.errors import ParameterError, SelectionError
from pvharness.shared import adiabatic, cable_ampacity


@dataclass(frozen=True)
class Source:
    units: int
    iac_nom_a: float
    iac_max_a: float
    line_voltage_v: float
    load_kw: float
    phases: int = 3
    load_efficiency: float = 1.0
    load_power_factor: float = 1.0
    export: bool = False  # the plant may deliver its whole current through the service entrance


@dataclass(frozen=True)
class Study:
    breaker_a: float
    main_breaker_a: float
    cable: object
    drop_v: float
    drop_pct: float
    loss_pct: float
    coordinated: bool
    drop_ok: bool
    load_current_a: float
    ct_primary_a: object  # None when the installation has no export control, so no meter
    i2_a: float = 0.0  # conventional operating current of the breaker
    i2_limit_a: float = 0.0  # what the conductor allows
    ampacity_parts: object = None  # (ampacity at 30 C, ambient factor, grouping factor) when read from the tables


def rating(ratings, required, what):
    """Smallest standard rating that covers the required current."""
    for value in ratings:
        if value >= required:
            return value
    raise SelectionError(f"no {what} rating covers {required:.0f} A; extend the list")


def phase_factor(phases):
    """Single phase: go and return conductor. Three phase: balanced load."""
    return {1: (2.0, 1.0), 3: (math.sqrt(3), math.sqrt(3))}[phases]  # (voltage drop, power)


def voltage_drop(current_a, length_m, resistance_ohm_km, phases=3):
    return phase_factor(phases)[0] * current_a * length_m * resistance_ohm_km / 1000


def fault_bound_ka(transformers, line_voltage_v, cable=None, voltage_factor=1.0, tolerance_pct=0.0):
    """Three phase fault current of parallel transformers on an unlimited network.

    It is an upper bound only with the voltage factor of the standard in use and the lowest impedance tolerance. The
    magnitudes of transformer and cable are added in quadrature, which never exceeds the magnitude of their sum while
    both are resistive-inductive.
    """
    admittance = sum(t.rated_kva * 1000 / (line_voltage_v ** 2 * t.impedance_pct / 100) for t in transformers)
    impedance = (1 - tolerance_pct / 100) / admittance
    if cable is not None:
        impedance = math.hypot(impedance, math.hypot(cable.resistance_ohm_km, cable.reactance_ohm_km)
                               * cable.length_m / 1000)
    return voltage_factor * line_voltage_v / (math.sqrt(3) * impedance) / 1000


@dataclass(frozen=True)
class FaultStudy:
    network_ka: float
    inverters_ka: float
    total_ka: float
    breaking_ok: bool
    k: float
    let_through_a2s: float
    min_section_mm2: float
    thermal_ok: bool
    network_basis: str  # utility (declared) or transformers (calculated bound)


def network_fault_ka(parameters, source):
    """Contribution of the network: the value given by the utility, or the bound from the declared transformers with
    the voltage factor and the impedance tolerance of the standard; None when neither is known."""
    fault = parameters.fault
    if fault is not None and fault.available_ka is not None:
        return fault.available_ka, "utility"
    declared = parameters.fault_voltage_factor is not None and parameters.impedance_tolerance_pct is not None
    if parameters.supply_transformers and declared and source.phases == 3:
        return fault_bound_ka(parameters.supply_transformers, source.line_voltage_v, parameters.supply_cable,
                              parameters.fault_voltage_factor, parameters.impedance_tolerance_pct), "transformers"
    return None, ""


def fault_study(parameters, source, cable):
    """Breaking capacity and thermal withstand of the feeder for the total fault current: the network contribution
    plus that of every inverter (IEC 60364-4-43, 434.5), against the breakers of generation and the head breaker of
    the board. None when the data of the check are missing."""
    fault = parameters.fault
    network, basis = network_fault_ka(parameters, source)
    if fault is None or network is None:
        return None
    inverters = source.units * parameters.protection.inverter_fault_factor * source.iac_nom_a / 1000
    total = network + inverters
    k = adiabatic.k_factor(fault.material, *adiabatic.temperatures(fault.insulation, cable.section_mm2))
    energy = fault.let_through_a2s if fault.let_through_a2s is not None else (total * 1000) ** 2 * fault.clearing_time_s
    minimum = adiabatic.minimum_section(energy, k)
    lowest = min(fault.breaking_capacity_ka, parameters.protection.short_circuit_ka)  # with the head of the board
    return FaultStudy(network, inverters, total, lowest >= total, k, energy, minimum,
                      minimum <= cable.section_mm2, basis)


def resolved_cables(parameters):
    """The feeder cables with their ampacity: the declared one, or the one the stored tables give."""
    feeder, tables = parameters.feeder, parameters.tables
    if feeder.install is None:
        return feeder.cables
    if tables is None:
        raise ParameterError("electrical-design.ac: the ampacity is not declared and no cable table was given")
    how = feeder.install
    return tuple(c if c.ampacity_a is not None else replace(c, ampacity_a=cable_ampacity.feeder_ampacity(
        tables, how.insulation, how.method, c.section_mm2, how.ambient_c, how.circuits, how.arrangement))
        for c in feeder.cables)


def exposed(cables, feeder):
    """A feeder in direct sunlight carries the additional factor on every ampacity (AEA 90364-7-771, 771.16.2.3.2)."""
    if not feeder.sun_exposed:
        return cables
    return tuple(replace(c, ampacity_a=c.ampacity_a * feeder.sun_factor) for c in cables)


def run(parameters, source):
    feeder, protection, metering = parameters.feeder, parameters.protection, parameters.metering
    cables = exposed(resolved_cables(parameters), feeder)
    breaker = rating(protection.breaker_ratings_a, source.iac_max_a * protection.breaker_margin, "feeder breaker")
    main = rating(protection.breaker_ratings_a, source.units * source.iac_max_a * protection.breaker_margin,
                  "main breaker")

    def drop_pct(cable, current):
        drop = voltage_drop(current, feeder.length_m, cable.resistance_ohm_km, source.phases)
        return drop / source.line_voltage_v * 100

    passing = [c for c in cables
               if c.ampacity_a >= breaker and drop_pct(c, source.iac_max_a) <= feeder.max_drop_pct]
    cable = passing[0] if passing else cables[-1]
    supply_va = source.load_kw * 1000 / (source.load_efficiency * source.load_power_factor)
    load_current = supply_va / (phase_factor(source.phases)[1] * parameters.nominal_voltage_v)
    metered = max(load_current, source.units * source.iac_max_a) if source.export else load_current
    primary = (rating(metering.ct_primaries_a, metered * metering.ct_margin, "current transformer")
               if metering.export_control else None)
    drop_v = voltage_drop(source.iac_max_a, feeder.length_m, cable.resistance_ohm_km, source.phases)
    i2 = breaker * protection.conventional_current_factor
    i2_limit = cable.ampacity_a * protection.overload_limit_factor
    parts = None
    if feeder.install is not None and not any(c.ampacity_a is not None for c in feeder.cables):
        how = feeder.install
        parts = cable_ampacity.feeder_ampacity_parts(parameters.tables, how.insulation, how.method, cable.section_mm2,
                                                     how.ambient_c, how.circuits, how.arrangement)
    return Study(breaker, main, cable, drop_v,
                 drop_pct(cable, source.iac_max_a), drop_pct(cable, source.iac_nom_a),
                 source.iac_max_a <= breaker <= cable.ampacity_a and i2 <= i2_limit,
                 drop_pct(cable, source.iac_max_a) <= feeder.max_drop_pct, load_current, primary, i2, i2_limit, parts)
