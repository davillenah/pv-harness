"""Validated inputs of the glare study: receptors around the site and the angular tolerance, with their source."""
from dataclasses import dataclass

from pvharness.core.errors import ParameterError
from pvharness.core.parameters import ParameterReader


@dataclass(frozen=True)
class Receptor:
    name: str
    kind: str
    bearing_deg: float  # direction from the array to the receptor, clockwise from north
    elevation_deg: float  # angle of the receptor above the horizontal seen from the array
    source: str


@dataclass(frozen=True)
class Parameters:
    receptors: tuple
    tolerance_deg: float  # half-angle of the reflected beam that counts as reaching a receptor
    tolerance_source: str
    step_minutes: int


def _source(reader, key="source"):
    text = str(reader.raw(key, "")).strip()
    if not text:
        raise ParameterError(f"{reader._where(key)}: say where the value comes from")
    return text


def _receptor(reader):
    return Receptor(reader.text("name"), reader.text("kind"), reader.number("bearing_deg", 0, 360),
                    reader.number("elevation_deg", -90, 90), _source(reader))


def parse(raw):
    root = ParameterReader(raw, "glare-study")
    items = root.raw("receptors")
    if not isinstance(items, list) or not items:
        raise ParameterError("glare-study.receptors: a list with at least one receptor")
    receptors = tuple(_receptor(ParameterReader(item, f"glare-study.receptors[{i}]")) for i, item in enumerate(items))
    if len({r.name for r in receptors}) != len(receptors):
        raise ParameterError("glare-study.receptors: every receptor needs its own name")
    beam = root.section("beam")
    return Parameters(receptors, beam.number("tolerance_deg", 0.1, 30), _source(beam),
                      root.integer("step_minutes", 1, 60) if root.raw("step_minutes", None) is not None else 5)
