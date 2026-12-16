"""Validated inputs of the grid connection study. Network data and limits carry their source."""
import math
from dataclasses import dataclass

from pvharness.core.errors import ParameterError
from pvharness.core.parameters import ParameterReader

MODES = ("absorbing", "injecting")


@dataclass(frozen=True)
class Parameters:
    short_circuit_ka: float
    x_over_r: float
    network_source: str
    power_factor: float
    reactive_mode: str
    rise_limit_pct: float
    min_ratio: float  # 0 when the project sets no minimum short-circuit ratio
    limits_source: str


def _source(reader, key):
    text = str(reader.raw(key, "")).strip()
    if not text:
        raise ParameterError(f"grid-connection.{key}: say where the values come from")
    return text


def parse(raw):
    reader = ParameterReader(raw, "grid-connection")
    network, operation, limits = reader.section("network"), reader.section("operation"), reader.section("limits")
    mode = operation.text("reactive_mode")
    if mode not in MODES:
        raise ParameterError(f"grid-connection.operation.reactive_mode: one of {', '.join(MODES)}")
    factor = operation.number("power_factor", 0.5, 1)
    if math.isclose(factor, 1) and mode == "injecting":
        mode = "absorbing"  # no reactive power either way
    return Parameters(network.number("short_circuit_ka", 0.1, 200), network.number("x_over_r", 0.05, 50),
                      _source(network, "source"), factor, mode, limits.number("voltage_rise_pct", 0.1, 20),
                      limits.number("min_short_circuit_ratio", 0, 100, default=0), _source(limits, "source"))
