"""Declared site data of the loads and foundations study. See docs/design-parameters.md.

Every section is optional: what the project does not declare stays an open matter. A design value that is declared
always comes with the source it was taken from.
"""
from dataclasses import dataclass

from pvharness.core.errors import ParameterError
from pvharness.core.parameters import ParameterReader

MAX_TEXT = 300
NAME = "site-loads-foundations"


@dataclass(frozen=True)
class Snow:
    load_pa: float
    source: str


@dataclass(frozen=True)
class Material:
    part: str
    material: str


@dataclass(frozen=True)
class Corrosion:
    category: str
    source: str
    materials: tuple


@dataclass(frozen=True)
class Zone:
    name: str
    installed: int
    tested: int
    tension_test_kn: object = None  # the test result per foundation that governs the zone
    lateral_test_kn: object = None


@dataclass(frozen=True)
class Foundation:
    kind: str
    zones: tuple
    uplift_kn: object = None  # total design uplift declared for the array, with its source
    lateral_kn: object = None  # total design horizontal action declared for the array
    actions_source: object = None
    factor: object = None  # factor applied to the design action before it meets the test value
    factor_source: object = None


@dataclass(frozen=True)
class Water:
    drainage: str
    flood_level_m: object = None  # above the ground at the array
    flood_source: object = None
    live_height_m: object = None  # lowest live part or equipment above the ground
    freeboard_m: object = None  # clearance required above the flood level


@dataclass(frozen=True)
class Dynamic:
    frequency_hz: object = None
    threshold_hz: object = None  # below it the structure is flexible, with the stored record that gives it
    threshold_source: object = None
    response_name: object = None
    response_value: object = None
    response_source: object = None  # where the declared response value comes from; no value without it


@dataclass(frozen=True)
class Geotechnical:
    """What the geotechnical specialist reports, received as it is: the harness does not derive soil data."""
    report: str
    soil: str
    source: str
    groundwater_depth_m: object = None
    allowable_bearing_kpa: object = None
    aggressiveness: object = None


@dataclass(frozen=True)
class Parameters:
    snow: object = None
    corrosion: object = None
    foundation: object = None
    water: object = None
    dynamic: object = None
    geotechnical: object = None


def text(reader, key, where):
    """A declared sentence or name: not empty, short and free of the markers of a template."""
    value = reader.text(key).strip()
    if not value or len(value) > MAX_TEXT or "@@" in value:
        raise ParameterError(f"{NAME}.{where}.{key}: expected a text of 1 to {MAX_TEXT} characters without '@@'")
    return value


def present(reader, key):
    return reader.raw(key, None) is not None


def optional_number(reader, key, minimum, maximum=None):
    return reader.number(key, minimum, maximum) if present(reader, key) else None


def sourced(reader, key, source_key, where, minimum):
    """A value and its source, both or neither: a design value without its source is not accepted."""
    value = optional_number(reader, key, minimum)
    return (value, text(reader, source_key, where)) if value is not None else (None, None)


def _snow(root):
    reader = root.section("snow")
    return Snow(reader.number("design_load_pa", 0), text(reader, "source", "snow"))


def _corrosion(root):
    reader = root.section("corrosion")
    materials = tuple(Material(text(i, "part", "corrosion.materials"), text(i, "material", "corrosion.materials"))
                      for i in reader.items("materials"))
    return Corrosion(text(reader, "category", "corrosion"), text(reader, "source", "corrosion"), materials)


def _zone(reader):
    installed = reader.integer("installed", 1)
    return Zone(text(reader, "name", "foundation.zones"), installed, reader.integer("tested", 0, installed),
                optional_number(reader, "tension_test_kn", 0), optional_number(reader, "lateral_test_kn", 0))


def _foundation(root):
    reader = root.section("foundation")
    zones = tuple(_zone(i) for i in reader.items("zones"))
    if len({z.name for z in zones}) != len(zones):
        raise ParameterError(f"{NAME}.foundation.zones: every zone needs its own name")
    uplift, lateral = (optional_number(reader, k, 0) for k in ("design_uplift_kn", "design_lateral_kn"))
    actions = text(reader, "design_actions_source", "foundation") if uplift is not None or lateral is not None else None
    factor, factor_source = sourced(reader, "action_factor", "action_factor_source", "foundation", 1)
    return Foundation(text(reader, "kind", "foundation"), zones, uplift, lateral, actions, factor, factor_source)


def _water(root):
    reader = root.section("water")
    level, source = sourced(reader, "flood_level_m", "flood_level_source", "water", 0)
    return Water(text(reader, "drainage", "water"), level, source, optional_number(reader, "live_height_m", 0),
                 optional_number(reader, "freeboard_m", 0))


def _dynamic(root):
    reader = root.section("dynamic")
    threshold, source = sourced(reader, "threshold_hz", "threshold_source", "dynamic", 0)
    value, response_source = sourced(reader, "response_value", "response_source", "dynamic", 0)
    return Dynamic(optional_number(reader, "lowest_frequency_hz", 0), threshold, source,
                   text(reader, "response_name", "dynamic") if value is not None else None, value, response_source)


def _geotechnical(root):
    reader = root.section("geotechnical")
    return Geotechnical(text(reader, "report", "geotechnical"), text(reader, "soil", "geotechnical"),
                        text(reader, "source", "geotechnical"), optional_number(reader, "groundwater_depth_m", 0),
                        optional_number(reader, "allowable_bearing_kpa", 0),
                        text(reader, "aggressiveness", "geotechnical") if present(reader, "aggressiveness") else None)


SECTIONS = (("snow", _snow), ("corrosion", _corrosion), ("foundation", _foundation), ("water", _water),
            ("dynamic", _dynamic), ("geotechnical", _geotechnical))


def parse(raw):
    root = ParameterReader(raw, NAME)
    return Parameters(**{key: read(root) for key, read in SECTIONS if present(root, key)})
