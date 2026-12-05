"""The implantation adopted by the project: the areas the user defined, or the reference structure."""
from dataclasses import dataclass

from pvharness.shared.geometry import placements
from pvharness.shared.implantation import AUTO, place

STRUCTURE_AREA = "A1"


@dataclass(frozen=True)
class Zone:
    id: str
    name: str
    mode: str
    orientation: str
    count: int
    kwp: float
    excluded: int


@dataclass(frozen=True)
class Plan:
    user_defined: bool
    zones: tuple
    placements: tuple
    count: int
    kwp: float
    module_area_m2: float
    row_bearing_deg: float


def _plan(user_defined, zones, placed, module, bearing):
    count = len(placed)
    return Plan(user_defined, zones, placed, count, count * module.pmax_w / 1000,
                count * module.length_m * module.width_m, bearing)


def build(areas, context, study, structure_name):
    bearing = (context.azimuth + 90) % 360
    if not areas:
        chosen = study.chosen
        placed = tuple(dict(p, area=STRUCTURE_AREA) for p in placements(chosen.layout, context.geometry, bearing))
        zone = Zone(STRUCTURE_AREA, structure_name, AUTO, chosen.orientation, chosen.layout.count, chosen.layout.kwp, 0)
        return _plan(False, (zone,), placed, context.module, bearing)
    results = place(areas, context.module, context.configuration, context.geometry, context.tilt)
    zones = tuple(Zone(r.area.id, r.area.name, r.area.mode, r.orientation, len(r.placements),
                       len(r.placements) * context.module.pmax_w / 1000, r.excluded) for r in results)
    placed = tuple(p for r in results for p in r.placements)
    return _plan(True, zones, placed, context.module, bearing)
