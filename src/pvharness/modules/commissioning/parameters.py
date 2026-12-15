"""Validated inputs of the commissioning protocol. Limits taken from a standard carry their source."""
from dataclasses import dataclass

from pvharness.core.errors import ParameterError
from pvharness.core.parameters import ParameterReader

BASES = ("voc_cold_max", "voc_stc")


@dataclass(frozen=True)
class Reference:
    irradiance_wm2: float
    cell_temperature_c: float
    source: str


@dataclass(frozen=True)
class Tolerance:
    voc_pct: float
    isc_pct: float
    source: str


@dataclass(frozen=True)
class InsulationRow:
    up_to_v: float
    test_voltage_v: float
    min_mohm: float


@dataclass(frozen=True)
class Insulation:
    basis: str
    factor: float
    rows: tuple
    source: str


@dataclass(frozen=True)
class Parameters:
    reference: Reference
    tolerance: Tolerance
    insulation: Insulation


def _source(reader, path):
    source = reader.raw("source", "")
    if not str(source).strip():
        raise ParameterError(f"commissioning.{path}.source: say where the values come from")
    return str(source)


def _insulation(reader):
    basis = reader.text("basis")
    if basis not in BASES:
        raise ParameterError(f"commissioning.insulation.basis: one of {', '.join(BASES)}")
    factor = reader.number("factor", 1, 2) if basis == "voc_stc" else 1.0
    rows = []
    for index, raw in enumerate(reader.raw("rows")):
        row = ParameterReader(raw, f"commissioning.insulation.rows[{index}]")
        rows.append(InsulationRow(row.number("up_to_v", 1), row.number("test_voltage_v", 1),
                                  row.number("min_mohm", 0.001)))
    if not rows or [r.up_to_v for r in rows] != sorted(r.up_to_v for r in rows):
        raise ParameterError("commissioning.insulation.rows: give the rows in rising order of system voltage")
    return Insulation(basis, factor, tuple(rows), _source(reader, "insulation"))


def parse(raw):
    reader = ParameterReader(raw, "commissioning")
    ref, tol = reader.section("reference"), reader.section("tolerance")
    return Parameters(
        Reference(ref.number("irradiance_wm2", 100, 1200), ref.number("cell_temperature_c", -20, 85),
                  _source(ref, "reference")),
        Tolerance(tol.number("voc_pct", 0.1, 20), tol.number("isc_pct", 0.1, 30), _source(tol, "tolerance")),
        _insulation(reader.section("insulation")))
