"""Declared data of the wind study of a ground mounted array. See docs/design-parameters.md.

Every value is a fact of the site or of the structure (a map, a drawing, a catalogue) and comes with its source.
"""
from dataclasses import dataclass

from pvharness.core.errors import ParameterError
from pvharness.core.parameters import ParameterReader
from pvharness.shared import velocity_pressure

NAME = "ground-wind"


@dataclass(frozen=True)
class Climate:
    speed_m_s: float
    exposure: str
    kzt: float
    kd: float
    altitude_m: float
    source: str


@dataclass(frozen=True)
class Structure:
    lower_edge_m: float  # height of the lower edge of the panels above the ground
    support_spacing_m: float  # distance between supports along the row
    dead_load_kpa: float  # weight of the structure per unit of plane area, modules excluded
    damping: float  # damping ratio of the structure
    gap_m: float  # gap between panels along the row
    opening_m: float  # largest opening along a row (expansion joints, access)
    blockage_pct: float  # area blocked by supports below the lower edge, over a length of 4 Lc
    source: str


@dataclass(frozen=True)
class Parameters:
    climate: Climate
    structure: Structure


def _source(reader, section):
    text = reader.text("source", "")
    if not text.strip():
        raise ParameterError(f"{NAME}.{section}.source: give the source of the declared values")
    return text


def parse(raw):
    root = ParameterReader(raw, NAME)
    c, s = root.section("climate"), root.section("structure")
    exposure = c.text("exposure")
    if exposure not in velocity_pressure.exposures():
        raise ParameterError(f"{NAME}.climate.exposure: one of {', '.join(velocity_pressure.exposures())}")
    climate = Climate(c.number("basic_speed_m_s", 10, 100), exposure, c.number("topographic_factor", 1, 3),
                      c.number("directionality_factor", 0.5, 1), c.number("ground_altitude_m", -100, 6000),
                      _source(c, "climate"))
    structure = Structure(s.number("lower_edge_height_m", 0, 10), s.number("support_spacing_m", 0.1, 20),
                          s.number("dead_load_kpa", 0, 5), s.number("damping_ratio", 0.01, 0.05),
                          s.number("panel_gap_m", 0, 1), s.number("row_opening_m", 0, 50),
                          s.number("support_blockage_pct", 0, 100), _source(s, "structure"))
    return Parameters(climate, structure)
