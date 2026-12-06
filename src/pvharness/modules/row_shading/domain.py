"""Rows of the reference surface as placed by the layout, and the irradiation they lose. Pure functions."""
import math
from dataclasses import dataclass

from pvharness.core.errors import SelectionError
from pvharness.shared import row_shading

SAME_ROW_M = 0.01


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
        raise SelectionError("row-shading: the reference surface holds no module")
    positions = []
    for across in sorted(p["across_m"] for p in placed):
        if not positions or across - positions[-1] > SAME_ROW_M:
            positions.append(across)
    depth = placed[0]["size_across_m"]
    steps = [b - a for a, b in zip(positions, positions[1:])]
    return Rows(len(positions), min(steps, default=0.0), depth, depth / math.cos(math.radians(tilt_deg)))


def run(months, plane, rows):
    if rows.count < 2:
        return Study(rows, tuple(0.0 for _ in months), 0.0)
    found = row_shading.monthly(months, plane, rows.slope_m, rows.pitch_m, rows.count)
    annual = row_shading.annual_loss_pct(months, plane, rows.slope_m, rows.pitch_m, rows.count)
    return Study(rows, tuple(lost / total * 100 for total, lost in found), annual)
