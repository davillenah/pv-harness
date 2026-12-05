"""User-defined implantation: any number of rectangular areas, filled automatically or by hand. Pure functions.

An area may be a surface with its own module plane (tilt and azimuth); otherwise it takes that of the array. Positions are given in the frame of each area: ``along`` from
its start on the row axis and ``across`` from that axis. Area origins and the results are east/north of the site
origin.
"""
import math
from dataclasses import dataclass, replace

from pvharness.core.errors import ParameterError
from pvharness.core.parameters import ParameterReader
from pvharness.shared.geometry import layout, module_id, placements
from pvharness.shared.orientation import ORIENTATIONS

AUTO, MANUAL = "auto", "manual"
TOLERANCE = 1e-6


@dataclass(frozen=True)
class Rectangle:
    name: str
    along_m: float
    across_m: float
    size_along_m: float
    size_across_m: float

    def overlaps(self, other):
        return (abs(self.along_m - other.along_m) * 2 < self.size_along_m + other.size_along_m - TOLERANCE
                and abs(self.across_m - other.across_m) * 2 < self.size_across_m + other.size_across_m - TOLERANCE)


@dataclass(frozen=True)
class Area:
    id: str
    name: str
    origin_east_m: float
    origin_north_m: float
    row_bearing_deg: float
    length_m: float
    width_m: float
    mode: str
    orientation: object  # None: the configuration selected for the module
    max_rows: object  # None: the value of the reference structure
    exclusions: tuple
    modules: tuple  # (along, across) centres, manual mode
    tilt_deg: object = None  # None: the plane of the array
    azimuth_deg: object = None


@dataclass(frozen=True)
class AreaResult:
    area: Area
    orientation: str
    placements: tuple
    excluded: int


def _exclusion(reader):
    """Zone where no module may stand, given by its centre and size."""
    return Rectangle(reader.text("name"), reader.number("along_m"), reader.number("across_m"),
                     reader.number("length_m", 0.01), reader.number("width_m", 0.01))


def _area(reader):
    mode = reader.text("mode", AUTO)
    if mode not in (AUTO, MANUAL):
        raise ParameterError(f"{reader.text('id')}: mode must be {AUTO!r} or {MANUAL!r}")
    tilt = reader.number("tilt_deg", 0, 90) if reader.raw("tilt_deg", None) is not None else None
    azimuth = reader.number("azimuth_deg", 0, 360) if reader.raw("azimuth_deg", None) is not None else None
    names = tuple(o.name.lower() for o in ORIENTATIONS)
    orientation = reader.raw("orientation", None)
    if orientation is not None and str(orientation).lower() not in names:
        raise ParameterError(f"{reader.text('id')}.orientation: use one of {', '.join(names)}")
    exclusions = tuple(_exclusion(item) for item in reader.items("exclusions")) if reader.raw("exclusions", []) else ()
    modules = ()
    if mode == MANUAL:
        modules = tuple((item.number("along_m"), item.number("across_m")) for item in reader.items("modules"))
    rows = reader.integer("max_rows", 1) if reader.raw("max_rows", None) is not None else None
    return Area(reader.text("id"), reader.text("name"), reader.number("origin_east_m"),
                reader.number("origin_north_m"), reader.number("row_bearing_deg", 0, 360),
                reader.number("length_m", 0.1), reader.number("width_m", 0.1), mode, orientation, rows, exclusions,
                modules, tilt, azimuth)


def parse(reader):
    """Areas of the ``implantation`` section."""
    areas = tuple(_area(item) for item in reader.items("areas"))
    ids = [a.id for a in areas]
    if len(set(ids)) != len(ids):
        raise ParameterError("implantation.areas: ids must be unique")
    return areas


def _orientation(area, configuration):
    wanted = str(area.orientation or configuration).lower()
    return next(o for o in ORIENTATIONS if o.name.lower() == wanted)


def _located(area, along, across, row, along_size, across_size):
    bearing = math.radians(area.row_bearing_deg)
    east = area.origin_east_m + along * math.sin(bearing) + across * math.cos(bearing)
    north = area.origin_north_m + along * math.cos(bearing) - across * math.sin(bearing)
    return dict(area=area.id, row=row, along_m=round(along, 3), across_m=round(across, 3), east_m=round(east, 3),
                north_m=round(north, 3), size_along_m=round(along_size, 3), size_across_m=round(across_size, 3))


def _footprint(item):
    return Rectangle("", item["along_m"], item["across_m"], item["size_along_m"], item["size_across_m"])


def _automatic(area, module, orientation, geometry, tilt_deg):
    own = replace(geometry, length_m=area.length_m, width_m=area.width_m, modules_removed=0,
                  max_rows=area.max_rows or geometry.max_rows)
    if own.spacing and area.azimuth_deg is not None:
        own = replace(own, spacing=replace(own.spacing, azimuth=area.azimuth_deg))
    result = layout(module, orientation, own, tilt_deg)
    if not result.admissible:
        raise ParameterError(f"area {area.id}: no module fits")
    candidates = [_located(area, p["along_m"], p["across_m"], p["row"], p["size_along_m"], p["size_across_m"])
                  for p in placements(result, own, area.row_bearing_deg)]
    kept = [c for c in candidates if not any(_footprint(c).overlaps(zone) for zone in area.exclusions)]
    return kept, len(candidates) - len(kept)


def _manual(area, module, orientation, geometry, tilt_deg):
    along_size, side = orientation.sides(module)
    across_size = side * math.cos(math.radians(tilt_deg))
    half_width = area.width_m / 2 + geometry.max_overhang_m
    placed = []
    for number, (along, across) in enumerate(area.modules, start=1):
        label = f"area {area.id}, module {number}"
        own = Rectangle(label, along, across, along_size, across_size)
        if (along - along_size / 2 < -TOLERANCE or along + along_size / 2 > area.length_m + TOLERANCE
                or abs(across) + across_size / 2 > half_width + TOLERANCE):
            raise ParameterError(f"{label}: outside the area")
        zone = next((z for z in area.exclusions if own.overlaps(z)), None)
        if zone:
            raise ParameterError(f"{label}: stands on the excluded zone {zone.name!r}")
        if any(own.overlaps(_footprint(other)) for other in placed):
            raise ParameterError(f"{label}: overlaps another module")
        row = 1 + sorted({a for _, a in area.modules}).index(across)
        placed.append(_located(area, along, across, row, along_size, across_size))
    return placed, 0


def place(areas, module, configuration, geometry, tilt_deg):
    """Every module of every area, numbered continuously in the order of the areas."""
    results, count = [], 0
    for area in areas:
        orientation = _orientation(area, configuration)
        fill = _manual if area.mode == MANUAL else _automatic
        tilt = tilt_deg if area.tilt_deg is None else area.tilt_deg
        found, excluded = fill(area, module, orientation, geometry, tilt)
        numbered = []
        for item in found:
            count += 1
            numbered.append(dict(module=module_id(count), **item))
        results.append(AreaResult(area, orientation.name, tuple(numbered), excluded))
    if not count:
        raise ParameterError("implantation: no module remains after the exclusions")
    return tuple(results)
