"""Pure calculation of the expected capacity at the reporting conditions and of the monitoring sensors.

The cell temperature follows the NMOT linear model of the design basis. The expected DC power is the array rating
scaled with irradiance and corrected for temperature, less the DC losses and the derate declared for the test; the
AC power adds the inverter efficiency and the AC losses and never exceeds the AC rating.
"""
import math
from dataclasses import dataclass


@dataclass(frozen=True)
class SensorCount:
    quantity: str
    count: int
    source: str


@dataclass(frozen=True)
class Study:
    cell_c: float
    dc_kw: float
    expected_kw: float
    limited: bool
    acceptance_kw: float
    sensors: tuple


def cell_temperature(ambient_c, irradiance, nmot_c, nmot_ambient_c, nmot_irradiance):
    return ambient_c + (nmot_c - nmot_ambient_c) * irradiance / nmot_irradiance


def expected(p, design):
    rep, acc = p.reporting, p.acceptance
    cell = cell_temperature(rep.ambient_c, rep.irradiance_wm2, design["nmot_c"], design["nmot_ambient_c"],
                            design["nmot_irradiance"])
    dc = (design["kwp"] * rep.irradiance_wm2 / 1000 * (1 + design["g_pmax_pct"] / 100 * (cell - 25))
          * (1 - design["dc_loss_pct"] / 100) * (1 - acc.test_derate_pct / 100))
    ac = dc * design["efficiency"] * (1 - design["ac_loss_pct"] / 100)
    return cell, dc, min(ac, design["ac_kw"]), ac > design["ac_kw"]


def sensors(items, kwp):
    return tuple(SensorCount(s.quantity, max(s.minimum, math.ceil(kwp / 1000 * s.per_mwp - 1e-9)), s.source)
                 for s in items)


def run(p, design):
    cell, dc, ac, limited = expected(p, design)
    return Study(cell, dc, ac, limited, ac * (1 - p.acceptance.tolerance_pct / 100), sensors(p.sensors, design["kwp"]))
