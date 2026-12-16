"""Validated inputs of the battery dispatch: the battery data with their source."""
from dataclasses import dataclass

from pvharness.core.errors import ParameterError
from pvharness.core.parameters import ParameterReader


@dataclass(frozen=True)
class Parameters:
    usable_kwh: float
    power_kw: float
    round_trip_pct: float
    source: str


def parse(raw):
    reader = ParameterReader(raw, "storage-dispatch")
    battery = reader.section("battery")
    source = str(battery.raw("source", "")).strip()
    if not source:
        raise ParameterError("storage-dispatch.battery.source: say where the battery data come from")
    return Parameters(battery.number("usable_kwh", 0.1, 100000), battery.number("power_kw", 0.1, 100000),
                      battery.number("round_trip_pct", 50, 100), source)
