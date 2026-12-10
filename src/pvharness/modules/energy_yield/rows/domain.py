"""Rows of the reference surface as placed by the layout, and the irradiation they lose. Pure functions."""
import math
from dataclasses import dataclass

from pvharness.core.errors import SelectionError
from pvharness.shared import hourly, row_shading

SAME_ROW_M = 0.01
PLACEMENT_DIGITS = 6  # placements are stored as differences of positions: drop float noise below a micrometre
BEARING_TOLERANCE_DEG = 1.0
COPLANAR, BEARING = "not-spaced", "bearing"  # why a surface with several rows is not studied


@dataclass(frozen=True)
class Rows:
    count: int
    pitch_m: float
    depth_m: float
    slope_m: float


@dataclass(frozen=True)
class Study:
    rows: Rows
    monthly_pct: tuple
    annual_pct: float


def rows_of(placements, reference_area, tilt_deg):
    """The rows of one surface, from the position of every module on it."""
    placed = [p for p in placements if p.get("area", reference_area) == reference_area]
    if not placed:
        raise SelectionError("energy-yield.rows: the reference surface holds no module")
    positions = []
    for across in sorted(p["across_m"] for p in placed):
        if not positions or across - positions[-1] > SAME_ROW_M:
            positions.append(across)
    depth = placed[0]["size_across_m"]
    steps = [b - a for a, b in zip(positions, positions[1:])]
    return Rows(len(positions), round(min(steps, default=0.0), PLACEMENT_DIGITS), depth, depth / math.cos(math.radians(tilt_deg)))


def run(months, plane, rows):
    if rows.count < 2:
        return Study(rows, tuple(0.0 for _ in months), 0.0)
    found = row_shading.monthly(months, plane, rows.slope_m, rows.pitch_m, rows.count)
    annual = row_shading.annual_loss_pct(months, plane, rows.slope_m, rows.pitch_m, rows.count)
    return Study(rows, tuple(lost / total * 100 for total, lost in found), annual)


@dataclass(frozen=True)
class Surface:
    name: str
    modules: int
    tilt_deg: float
    azimuth_deg: float
    study: object  # None: not studied
    rows: Rows
    reason: str = ""


@dataclass(frozen=True)
class Field:
    surfaces: tuple
    monthly_pct: object  # None when some surface is not studied
    annual_pct: object


def _across_rows(area, azimuth):
    """Rows must run at right angles to the azimuth of their plane."""
    difference = (area["row_bearing_deg"] - azimuth - 90) % 180
    return min(difference, 180 - difference) <= BEARING_TOLERANCE_DEG


def run_field(months, reference, areas, placements):
    """Every surface with its own plane, weighted by its modules. Positions of rows not declared as spaced may be
    one continuous slope, so they are never read as separate rows."""
    found = []
    for area in areas:
        placed = [p for p in placements if p.get("area", areas[0]["id"]) == area["id"]]
        if not placed:
            continue
        tilt, azimuth = area.get("tilt_deg", reference.tilt_deg), area.get("azimuth_deg", reference.azimuth_deg)
        rows = rows_of(placed, areas[0]["id"] if "area" not in placed[0] else area["id"], tilt)
        plane = hourly.Plane(reference.latitude_deg, tilt, azimuth, reference.albedo)
        reason = ""
        if rows.count > 1 and not area.get("spaced"):
            reason = COPLANAR
        elif rows.count > 1 and not _across_rows(area, azimuth):
            reason = BEARING
        study = None if reason else run(months, plane, rows)
        found.append(Surface(area.get("name", area["id"]), len(placed), tilt, azimuth, study, rows, reason))
    if not found:
        raise SelectionError("energy-yield.rows: no surface holds any module")
    if any(s.study is None for s in found):
        return Field(tuple(found), None, None)
    total = sum(s.modules for s in found)
    monthly = tuple(sum(s.modules * s.study.monthly_pct[i] for s in found) / total for i in range(len(months)))
    return Field(tuple(found), monthly, sum(s.modules * s.study.annual_pct for s in found) / total)
