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
    tilt_deg: object = None  # only for a surface with its own plane
    azimuth_deg: object = None
    row_bearing_deg: object = None  # only for rows placed apart from each other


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


def _own_plane(area, context):
    """Tilt and azimuth of an area when they differ from those of the array."""
    tilt = context.tilt if area.tilt_deg is None else area.tilt_deg
    azimuth = context.azimuth if area.azimuth_deg is None else area.azimuth_deg
    return (tilt, azimuth) if (tilt, azimuth) != (context.tilt, context.azimuth) else (None, None)


def build(areas, context, study, structure_name):
    bearing = (context.azimuth + 90) % 360
    if not areas:
        chosen = study.chosen
        placed = tuple(dict(p, area=STRUCTURE_AREA) for p in placements(chosen.layout, context.geometry, bearing))
        zone = Zone(STRUCTURE_AREA, structure_name, AUTO, chosen.orientation, chosen.layout.count, chosen.layout.kwp, 0,
                    row_bearing_deg=bearing if context.geometry.spacing else None)
        return _plan(False, (zone,), placed, context.module, bearing)
    results = place(areas, context.module, study.chosen.orientation, context.geometry, context.tilt)
    zones = tuple(Zone(r.area.id, r.area.name, r.area.mode, r.orientation, len(r.placements),
                       len(r.placements) * context.module.pmax_w / 1000, r.excluded, *_own_plane(r.area, context),
                       row_bearing_deg=r.area.row_bearing_deg if context.geometry.spacing and r.area.mode == AUTO else None)
                  for r in results)
    placed = tuple(p for r in results for p in r.placements)
    return _plan(True, zones, placed, context.module, bearing)
