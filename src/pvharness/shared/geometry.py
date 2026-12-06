"""Layout of one orientation of a module on a long, narrow structure."""
import math
from dataclasses import dataclass

from pvharness.shared.allowance import Allowance, longest_row
from pvharness.shared.row_spacing import pitch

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
    spacing: object = None  # row_spacing.Spacing: tilted rows apart from each other; None: coplanar rows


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


@dataclass(frozen=True)
class SpacedLayout(Layout):
    row_depth_m: float = 0.0
    row_step_m: float = 0.0


def layout_from(data):
    """The layout of one orientation from its published values."""
    return SpacedLayout(**data) if "row_step_m" in data else Layout(**data)


def row_depth_and_step(result, geometry):
    """Horizontal depth of one row and distance between the front edges of two rows."""
    if isinstance(result, SpacedLayout):
        return result.row_depth_m, result.row_step_m
    rows = max(result.rows, 1)
    depth = (result.projected_width_m - (rows - 1) * geometry.gap_m) / rows
    return depth, depth + geometry.gap_m


def layout(candidate, orientation, geometry, tilt_deg):
    """Maximum number of modules of one orientation, keeping the structural allowance along the row.

    ``candidate`` is anything with ``length_m``, ``width_m`` and ``pmax_w``.
    """
    along, across = orientation.sides(candidate)
    projected = across * math.cos(math.radians(tilt_deg))
    gap = geometry.gap_m
    step = pitch(geometry.spacing, across, tilt_deg, gap) if geometry.spacing else projected + gap
    free = geometry.width_m + 2 * geometry.max_overhang_m - projected
    rows = min(geometry.max_rows, int(free / step + TOLERANCE) + 1) if free > -TOLERANCE else 0
    ideal = int((geometry.length_m + gap) / (along + gap) + TOLERANCE)
    row = longest_row(geometry.length_m, along, gap, geometry.allowance, geometry.modules_removed)
    count = rows * row.modules
    shown_rows = max(rows, 1)  # the geometry of one row is reported even when it does not fit
    total_width = projected + (shown_rows - 1) * step
    values = (count > 0, rows, row.modules, count, count * candidate.pmax_w / 1000, along, total_width,
              max(0.0, (total_width - geometry.width_m) / 2), row.occupied_m,
              row.occupied_m / geometry.length_m * 100, rows * (ideal - row.modules), row.segments,
              row.expansion_breaks, row.walkways, (geometry.length_m - row.occupied_m) / 2)
    return SpacedLayout(*values, projected, step) if geometry.spacing else Layout(*values)


def module_id(number):
    """Identifier of the n-th module, counted row by row from the start of the structure."""
    return f"M{number:03d}"


def row_starts(result, geometry):
    """Distance from the start of the structure to the near edge of every module of a row, row centred."""
    pitch = result.along_m + geometry.gap_m
    allowance = geometry.allowance
    per_segment = max(1, int((allowance.rail_segment_max_m + geometry.gap_m) / pitch + TOLERANCE))
    walkway_at = result.segments // 2
    position, starts = result.end_clearance_m, []
    for index in range(result.per_row):
        if index and index % per_segment == 0:
            walkway = result.walkways and index // per_segment == walkway_at
            extra = allowance.walkway_width_m if walkway else allowance.expansion_break_gap_m
            position += extra - geometry.gap_m
        starts.append(position)
        position += pitch
    return starts


def placements(result, geometry, row_bearing_deg):
    """Centre of every module: along and across the structure axis, and east and north of its start."""
    width, step = row_depth_and_step(result, geometry)
    bearing = math.radians(row_bearing_deg)
    placed = []
    for row in range(result.rows):
        across = (row - (result.rows - 1) / 2) * step
        for start in row_starts(result, geometry):
            along = start + result.along_m / 2
            east = along * math.sin(bearing) + across * math.cos(bearing)
            north = along * math.cos(bearing) - across * math.sin(bearing)
            placed.append(dict(module=module_id(len(placed) + 1), row=row + 1, along_m=round(along, 3),
                               across_m=round(across, 3), east_m=round(east, 3), north_m=round(north, 3),
                               size_along_m=round(result.along_m, 3), size_across_m=round(width, 3)))
    return placed
