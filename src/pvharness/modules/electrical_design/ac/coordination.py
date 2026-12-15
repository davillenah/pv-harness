"""Selectivity, raceway fill and control response: checks of declared catalogue and regulation data. Pure functions.

None of the limits is a harness value: the selectivity limit comes from the manufacturer's table for the pair of
breakers, the fill limit from the regulation that applies (with its source) and the response time from the utility.
"""
import math
from dataclasses import dataclass, replace

from pvharness.core.errors import ParameterError


@dataclass(frozen=True)
class Selectivity:
    """Selectivity limit current Is of the pair head breaker / generation breaker, from the manufacturer's table."""
    limit_ka: float
    source: str


@dataclass(frozen=True)
class Raceway:
    name: str
    kind: str  # conduit (inner diameter) or tray (useful width × depth)
    cables: tuple  # (outer diameter mm, count)
    fill_limit_pct: float
    limit_source: str
    inner_diameter_mm: float = 0.0
    width_mm: float = 0.0
    depth_mm: float = 0.0

    @property
    def area_mm2(self):
        return math.pi * self.inner_diameter_mm ** 2 / 4 if self.kind == "conduit" else self.width_mm * self.depth_mm

    @property
    def cable_area_mm2(self):
        return sum(count * math.pi * diameter ** 2 / 4 for diameter, count in self.cables)

    @property
    def fill_pct(self):
        return self.cable_area_mm2 / self.area_mm2 * 100

    @property
    def ok(self):
        return self.fill_pct <= self.fill_limit_pct


@dataclass(frozen=True)
class Communications:
    monitoring_link: str
    fieldbus: str
    meter: str
    meter_class: str
    response_time_s: float  # of the export control, from its catalogue
    required_response_time_s: float  # by the utility
    requirement_source: str

    @property
    def ok(self):
        return self.response_time_s <= self.required_response_time_s


def selectivity_ok(selectivity, fault_ka):
    """Total selectivity up to the fault current: the downstream breaker clears alone while Ik ≤ Is."""
    return fault_ka <= selectivity.limit_ka


def parse_selectivity(reader):
    if reader.raw("selectivity", None) is None:
        return None
    section = reader.section("selectivity")
    return Selectivity(section.number("limit_ka", 0.1, 500), section.text("source"))


def parse_raceways(reader):
    if reader.raw("raceways", None) is None:
        return ()
    found = []
    for item in reader.items("raceways"):
        kind = item.text("kind")
        if kind not in ("conduit", "tray"):
            raise ParameterError(f"electrical-design.ac.raceways.kind: {kind!r} is not one of conduit, tray")
        cables = tuple((cable.number("diameter_mm", 1, 200), _count(cable)) for cable in item.items("cables"))
        sizes = ({"inner_diameter_mm": item.number("inner_diameter_mm", 5, 500)} if kind == "conduit" else
                 {"width_mm": item.number("width_mm", 20, 2000), "depth_mm": item.number("depth_mm", 10, 500)})
        found.append(Raceway(item.text("name"), kind, cables, item.number("fill_limit_pct", 1, 100),
                             item.text("limit_source"), **sizes))
    return tuple(found)


def _count(cable):
    """How many cables of a kind: a declared number, or what the design gives (CHG-247): `dc_section_mm2` counts the
    two conductors of every string of that section, `per_inverter` counts that many cables for each inverter."""
    if cable.raw("dc_section_mm2", None) is not None:
        return ("dc", cable.number("dc_section_mm2", 1, 400))
    if cable.raw("per_inverter", None) is not None:
        return ("inverter", cable.integer("per_inverter", 1, 20))
    return cable.integer("count", 1, 500)


def resolved(raceways, strings, inverters):
    """The raceways with every count derived from the design: the strings published by the DC design (with their
    section) and the number of inverters."""
    def count(value):
        if not isinstance(value, tuple):
            return value
        kind, amount = value
        if kind == "inverter":
            return amount * inverters
        return 2 * sum(1 for s in strings if s.get("section_mm2") == amount)
    found = []
    for r in raceways:
        cables = tuple((diameter, count(n)) for diameter, n in r.cables)
        found.append(replace(r, cables=tuple(c for c in cables if c[1])))
    return tuple(found)


def parse_communications(reader):
    if reader.raw("communications", None) is None:
        return None
    section = reader.section("communications")
    return Communications(section.text("monitoring_link"), section.text("fieldbus"), section.text("meter"),
                          section.text("meter_class"), section.number("response_time_s", 0.001, 600),
                          section.number("required_response_time_s", 0.001, 600), section.text("requirement_source"))
