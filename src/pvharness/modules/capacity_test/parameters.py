"""Validated inputs of the capacity test and the monitoring system. Every criterion carries its source."""
from dataclasses import dataclass

from pvharness.core.errors import ParameterError
from pvharness.core.parameters import ParameterReader


@dataclass(frozen=True)
class Reporting:
    irradiance_wm2: float
    ambient_c: float
    source: str


@dataclass(frozen=True)
class Acceptance:
    tolerance_pct: float
    test_derate_pct: float
    min_irradiance_wm2: float
    days: int
    source: str


@dataclass(frozen=True)
class Sensor:
    quantity: str
    per_mwp: float
    minimum: int
    source: str


@dataclass(frozen=True)
class Parameters:
    reporting: Reporting
    acceptance: Acceptance
    accuracy_class: str
    class_source: str
    sensors: tuple


def _source(reader):
    text = str(reader.raw("source", "")).strip()
    if not text:
        raise ParameterError(f"{reader._where('source')}: say where the values come from")
    return text


def _sensor(reader):
    return Sensor(reader.text("quantity"), reader.number("per_mwp", 0, 100), reader.integer("minimum", 0, 100),
                  _source(reader))


def parse(raw):
    reader = ParameterReader(raw, "capacity-test")
    rep, acc, mon = reader.section("reporting"), reader.section("acceptance"), reader.section("monitoring")
    sensors = tuple(_sensor(ParameterReader(item, f"capacity-test.monitoring.sensors[{i}]"))
                    for i, item in enumerate(mon.raw("sensors")))
    if not sensors:
        raise ParameterError("capacity-test.monitoring.sensors: give at least one measured quantity")
    return Parameters(
        Reporting(rep.number("irradiance_wm2", 200, 1200), rep.number("ambient_c", -30, 55), _source(rep)),
        Acceptance(acc.number("tolerance_pct", 0, 20), acc.number("test_derate_pct", 0, 20),
                   acc.number("min_irradiance_wm2", 100, 1000), acc.integer("days", 1, 60), _source(acc)),
        mon.text("accuracy_class"), _source(mon), sensors)
