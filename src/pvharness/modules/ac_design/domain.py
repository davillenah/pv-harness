"""Inverter feeders, protections, metering and earthing. Pure functions."""
import math
from dataclasses import dataclass

from pvharness.core.errors import SelectionError


@dataclass(frozen=True)
class Source:
    units: int
    iac_nom_a: float
    iac_max_a: float
    line_voltage_v: float
    load_kw: float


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
    ct_primary_a: float
    max_earth_resistance_ohm: float


def rating(ratings, required, what):
    """Smallest standard rating that covers the required current."""
    for value in ratings:
        if value >= required:
            return value
    raise SelectionError(f"no {what} rating covers {required:.0f} A; extend the list")


def voltage_drop(current_a, length_m, resistance_ohm_km):
    return math.sqrt(3) * current_a * length_m * resistance_ohm_km / 1000


def run(parameters, source):
    feeder, protection, metering = parameters.feeder, parameters.protection, parameters.metering
    breaker = rating(protection.breaker_ratings_a, source.iac_max_a * protection.breaker_margin, "feeder breaker")
    main = rating(protection.breaker_ratings_a, source.units * source.iac_max_a * protection.breaker_margin,
                  "main breaker")

    def drop_pct(cable, current):
        return voltage_drop(current, feeder.length_m, cable.resistance_ohm_km) / source.line_voltage_v * 100

    passing = [c for c in feeder.cables
               if c.ampacity_a >= breaker and drop_pct(c, source.iac_max_a) <= feeder.max_drop_pct]
    cable = passing[0] if passing else feeder.cables[-1]
    load_current = source.load_kw * 1000 / (math.sqrt(3) * parameters.nominal_voltage_v)
    primary = rating(metering.ct_primaries_a, load_current * metering.ct_margin, "current transformer")
    return Study(breaker, main, cable, voltage_drop(source.iac_max_a, feeder.length_m, cable.resistance_ohm_km),
                 drop_pct(cable, source.iac_max_a), drop_pct(cable, source.iac_nom_a),
                 source.iac_max_a <= breaker <= cable.ampacity_a,
                 drop_pct(cable, source.iac_max_a) <= feeder.max_drop_pct, load_current, primary,
                 protection.touch_voltage_v / (protection.rcd_ma / 1000))
