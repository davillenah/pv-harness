"""Pure calculation of the battery dispatch on the mean day of each month.

Each hour the PV surplus over the load charges the battery and the deficit discharges it, within its power and its
usable energy; the round-trip efficiency is split equally between charge and discharge. The mean day is repeated
until the state of charge at midnight repeats, so the result is the steady daily cycle of the month.
"""
import math
from dataclasses import dataclass

DAYS_TO_SETTLE = 5


@dataclass(frozen=True)
class Totals:
    pv_kwh: float
    load_kwh: float
    direct_kwh: float
    discharged_kwh: float
    charged_kwh: float
    export_kwh: float
    import_kwh: float


@dataclass(frozen=True)
class Study:
    without: Totals
    with_battery: Totals
    cycles: float
    self_consumption_without: float
    self_consumption_with: float
    autarky_without: float
    autarky_with: float


def _hour(pv, load, soc, p, efficiency):
    """Energy flows of one hour: direct use, charge (from PV), discharge (to load), new state of charge."""
    direct = min(pv, load)
    surplus, deficit = pv - direct, load - direct
    charge = min(surplus, p.power_kw, (p.usable_kwh - soc) / efficiency)
    discharge = min(deficit, p.power_kw, soc * efficiency)
    return direct, charge, discharge, soc + charge * efficiency - discharge / efficiency


def day(pv, load, p, soc=0.0):
    """Flows of one day from a state of charge: (direct, charge, discharge, export, import) and the final charge."""
    efficiency = math.sqrt(p.round_trip_pct / 100)
    sums = [0.0] * 5
    for power, demand in zip(pv, load):
        direct, charge, discharge, soc = _hour(power, demand, soc, p, efficiency)
        flows = (direct, charge, discharge, power - direct - charge, demand - direct - discharge)
        sums = [s + f for s, f in zip(sums, flows)]
    return sums, soc


def steady_day(pv, load, p):
    soc = 0.0
    for _ in range(DAYS_TO_SETTLE):
        sums, soc = day(pv, load, p, soc)
    return sums


def run(p, mean_day):
    load, days = mean_day["load_kw"], mean_day["days"]
    yearly = dict(pv=0.0, load=0.0, direct=0.0, charge=0.0, discharge=0.0, export=0.0, grid=0.0)
    for pv, n in zip(mean_day["pv_kw"], days):
        direct, charge, discharge, export, grid = steady_day(pv, load, p)
        for key, value in zip(yearly, (sum(pv), sum(load), direct, charge, discharge, export, grid)):
            yearly[key] += value * n
    y = yearly
    without = Totals(y["pv"], y["load"], y["direct"], 0.0, 0.0, y["pv"] - y["direct"], y["load"] - y["direct"])
    with_battery = Totals(y["pv"], y["load"], y["direct"], y["discharge"], y["charge"], y["export"], y["grid"])
    used = y["direct"] + y["charge"]
    return Study(without, with_battery, y["discharge"] / p.usable_kwh, y["direct"] / y["pv"], used / y["pv"],
                 y["direct"] / y["load"], (y["direct"] + y["discharge"]) / y["load"])
