"""Demand, storage and monthly balance. Pure functions.

The balance works with the average day of every month and passes all the energy through the battery, which is
conservative. It does not describe runs of cloudy days: those are covered by the adopted days of autonomy.
"""
import math
from dataclasses import dataclass

OFF_GRID, HYBRID = "off-grid", "hybrid"


@dataclass(frozen=True)
class Demand:
    daily_kwh: float
    essential_daily_kwh: float
    continuous_kw: float
    essential_kw: float
    surge_kw: float


@dataclass(frozen=True)
class Bank:
    required_kwh: float
    units: int
    installed_kwh: float
    discharge_c: float
    discharge_ok: bool


@dataclass(frozen=True)
class Month:
    number: int
    pv_kwh_day: float
    needed_kwh_day: float
    surplus_kwh: float
    deficit_kwh: float


@dataclass(frozen=True)
class Study:
    system: str
    demand: Demand
    bank: Bank
    inverter_kw: float
    months: tuple
    worst: Month
    pv_required_kwp: float
    annual_deficit_kwh: float
    annual_surplus_kwh: float
    generator_hours: object
    generator_covers_demand: bool
    supplied: bool  # the demand is met in every month by the array or by a declared source


def demand(loads):
    def energy(items):
        return sum(i.quantity * i.power_w * i.hours_per_day for i in items) / 1000

    def power(items):
        return sum(i.quantity * i.power_w * i.simultaneity for i in items) / 1000

    essential = [i for i in loads if i.essential]
    continuous = power(loads)
    surge = continuous + max((i.surge_factor - 1) * i.power_w for i in loads) / 1000
    return Demand(energy(loads), energy(essential), continuous, power(essential), surge)


def bank(parameters, system, need):
    """Off-grid: the whole demand for the days of autonomy. Hybrid: the essential power for the backup hours."""
    battery = parameters.battery
    if system == OFF_GRID:
        energy, power = need.daily_kwh * battery.autonomy_days, need.continuous_kw
    else:
        energy, power = need.essential_kw * battery.backup_hours, need.essential_kw
    required = energy / (battery.depth_of_discharge * battery.discharge_efficiency * parameters.inverter_efficiency)
    units = math.ceil(required / battery.unit_capacity_kwh - 1e-9)
    installed = units * battery.unit_capacity_kwh
    rate = power / parameters.inverter_efficiency / installed if installed else 0.0
    return Bank(required, units, installed, rate, rate <= battery.max_discharge_c)


def balance(parameters, need, monthly, dc_kwp):
    battery = parameters.battery
    needed = need.daily_kwh / (parameters.inverter_efficiency * battery.charge_efficiency
                               * battery.discharge_efficiency)
    months = []
    for number, month in enumerate(monthly, start=1):
        produced = dc_kwp * month["HT"] * parameters.performance_ratio
        difference = (produced - needed) * month["days"]
        months.append(Month(number, produced, needed, max(0.0, difference), max(0.0, -difference)))
    return tuple(months), needed


def run(parameters, system, monthly, dc_kwp):
    need = demand(parameters.loads)
    months, needed = balance(parameters, need, monthly, dc_kwp)
    worst = min(months, key=lambda m: m.pv_kwh_day)
    required_pv = needed / (min(m["HT"] for m in monthly) * parameters.performance_ratio)
    deficit = sum(m.deficit_kwh for m in months)
    generator = parameters.generator_kw
    covers = generator is not None and generator >= need.continuous_kw
    hours = deficit / generator if generator else None
    supplied = system == HYBRID or deficit <= 1e-9 or covers
    return Study(system, need, bank(parameters, system, need), need.continuous_kw * parameters.inverter_margin,
                 months, worst, required_pv, deficit, sum(m.surplus_kwh for m in months), hours, covers, supplied)
