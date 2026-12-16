"""Pure calculation of the grid connection study.

The network seen from the point of connection is a Thevenin source: its impedance follows from the short-circuit
current and the X/R ratio. The steady voltage rise caused by the export is the usual first-order expression
dU = (R P + X Q) / U^2, with Q negative when the inverters absorb reactive power.
"""
import math
from dataclasses import dataclass


@dataclass(frozen=True)
class Study:
    voltage_v: float
    export_kw: float
    rated_kw: float
    short_circuit_mva: float
    ratio: float
    resistance_ohm: float
    reactance_ohm: float
    reactive_kvar: float
    rise_pct: float
    rise_ok: bool
    ratio_ok: bool


def network(voltage_v, short_circuit_ka, x_over_r):
    """Short-circuit power in MVA and the resistance and reactance of the network in ohm."""
    power = math.sqrt(3) * voltage_v * short_circuit_ka * 1e3 / 1e6
    impedance = voltage_v ** 2 / (power * 1e6)
    angle = math.atan(x_over_r)
    return power, impedance * math.cos(angle), impedance * math.sin(angle)


def reactive(export_kw, power_factor, mode):
    q = export_kw * math.tan(math.acos(power_factor))
    if q < 1e-9:
        return 0.0
    return -q if mode == "absorbing" else q


def voltage_rise_pct(voltage_v, resistance, reactance, export_kw, reactive_kvar):
    return 100 * (resistance * export_kw + reactance * reactive_kvar) * 1e3 / voltage_v ** 2


def run(p, voltage_v, rated_kw, export_limit_kw):
    export = rated_kw if export_limit_kw is None else min(rated_kw, float(export_limit_kw))
    power, r, x = network(voltage_v, p.short_circuit_ka, p.x_over_r)
    q = reactive(export, p.power_factor, p.reactive_mode)
    rise = voltage_rise_pct(voltage_v, r, x, export, q)
    ratio = power * 1e3 / rated_kw
    return Study(voltage_v, export, rated_kw, power, ratio, r, x, q, rise, rise <= p.rise_limit_pct,
                 ratio >= p.min_ratio)
