"""Validated inputs of the carbon footprint: embodied emission factors of each part, with their source."""
from dataclasses import dataclass

from pvharness.core.errors import ParameterError
from pvharness.core.parameters import ParameterReader

BASES = ("kwp", "modules", "inverters", "system")


@dataclass(frozen=True)
class Part:
    item: str
    basis: str
    kg_co2e: float  # per unit of the basis
    source: str


def _part(reader):
    basis = reader.text("per")
    if basis not in BASES:
        raise ParameterError(f"{reader._where('per')}: one of {', '.join(BASES)}")
    source = str(reader.raw("source", "")).strip()
    if not source:
        raise ParameterError(f"{reader._where('source')}: say where the factor comes from")
    return Part(reader.text("item"), basis, reader.number("kg_co2e", 0, 1e7), source)


def parse(raw):
    items = ParameterReader(raw, "carbon-footprint").raw("parts")
    if not isinstance(items, list) or not items:
        raise ParameterError("carbon-footprint.parts: a list with at least one part")
    return tuple(_part(ParameterReader(item, f"carbon-footprint.parts[{i}]")) for i, item in enumerate(items))
