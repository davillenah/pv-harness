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
class Profile:
    """Rail or purlin that carries the modules between two supports (catalogue of the structure supplier)."""
    name: str
    section_modulus_cm3: float  # elastic or plastic, as the class of the section allows
    shear_area_cm2: float
    inertia_cm4: float
    yield_mpa: float
    elastic_modulus_mpa: float
    partial_factor: float  # gamma_M0 of the steel code adopted
    deflection_ratio: float  # allowed deflection L / ratio
    per_row: int  # profiles that share the chord of a row
    source: str


@dataclass(frozen=True)
class Clamps:
    per_module: int
    capacity_kn: float  # certified tension capacity of one clamp, design value
    source: str


@dataclass(frozen=True)
class Foundations:
    """How each support stands on the ground (drawings of the structure supplier)."""
    per_support: int  # posts, each with its own foundation, under one support: 1 or 2
    post_spacing_m: object  # horizontal distance between the two posts of a support; None with one post
    source: str


@dataclass(frozen=True)
class Parameters:
    climate: Climate
    structure: Structure
    profile: object = None  # Profile; None: the profile check stays open
    clamps: object = None  # Clamps; None: the clamp check stays open
    foundations: object = None  # Foundations; None: the actions on each foundation stay open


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
    profile = None
    if root.raw("profile", None) is not None:
        r = root.section("profile")
        profile = Profile(r.text("name"), r.number("section_modulus_cm3", 0.01, 1e5), r.number("shear_area_cm2", 0.01, 1e4),
                          r.number("inertia_cm4", 0.01, 1e6), r.number("yield_mpa", 100, 1000),
                          r.number("elastic_modulus_mpa", 50000, 250000), r.number("partial_factor", 1, 2),
                          r.number("deflection_ratio", 50, 1000), r.integer("per_row", 1, 10), _source(r, "profile"))
    clamps = None
    if root.raw("clamps", None) is not None:
        r = root.section("clamps")
        clamps = Clamps(r.integer("per_module", 2, 12), r.number("capacity_kn", 0.01, 100), _source(r, "clamps"))
    foundations = None
    if root.raw("foundations", None) is not None:
        r = root.section("foundations")
        per_support = r.integer("per_support", 1, 2)
        spacing = r.number("post_spacing_m", 0.1, 20) if per_support == 2 else None
        foundations = Foundations(per_support, spacing, _source(r, "foundations"))
    return Parameters(climate, structure, profile, clamps, foundations)
