"""Layout of one orientation of a module on a long, narrow structure."""
import math
from dataclasses import dataclass

from pvharness.shared.allowance import Allowance, longest_row

TOLERANCE = 1e-9


@dataclass(frozen=True)
class Geometry:
    length_m: float
    width_m: float
    gap_m: float
    max_overhang_m: float
    max_rows: int
    modules_removed: int
    mounting_type: str
    allowance: Allowance


@dataclass(frozen=True)
class Layout:
    admissible: bool
    rows: int
    per_row: int
    count: int
    kwp: float
    along_m: float
    projected_width_m: float
    overhang_m: float
    occupied_length_m: float
    length_use_pct: float
    removed: int
    segments: int
    expansion_breaks: int
    walkways: int
    end_clearance_m: float


def layout(candidate, orientation, geometry, tilt_deg):
    """Maximum number of modules of one orientation, keeping the structural allowance along the row.

    ``candidate`` is anything with ``length_m``, ``width_m`` and ``pmax_w``.
    """
    along, across = orientation.sides(candidate)
    projected = across * math.cos(math.radians(tilt_deg))
    gap = geometry.gap_m
    rows = min(geometry.max_rows,
               int((geometry.width_m + 2 * geometry.max_overhang_m + gap) / (projected + gap) + TOLERANCE))
    ideal = int((geometry.length_m + gap) / (along + gap) + TOLERANCE)
    row = longest_row(geometry.length_m, along, gap, geometry.allowance, geometry.modules_removed)
    count = rows * row.modules
    shown_rows = max(rows, 1)  # the geometry of one row is reported even when it does not fit
    total_width = shown_rows * projected + (shown_rows - 1) * gap
    return Layout(count > 0, rows, row.modules, count, count * candidate.pmax_w / 1000, along, total_width,
                  max(0.0, (total_width - geometry.width_m) / 2), row.occupied_m,
                  row.occupied_m / geometry.length_m * 100, rows * (ideal - row.modules), row.segments,
                  row.expansion_breaks, row.walkways, (geometry.length_m - row.occupied_m) / 2)
