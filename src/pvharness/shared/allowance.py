"""Space reserved along the structure for steelwork, supports, thermal expansion and access.

Modules are removed automatically until the row, with its breaks and walkways, leaves the required
clearance at both ends.
"""
import math
from dataclasses import dataclass

TOLERANCE = 1e-9


@dataclass(frozen=True)
class Allowance:
    end_clearance_min_m: float
    rail_segment_max_m: float
    expansion_break_gap_m: float
    walkway_count: int
    walkway_width_m: float


@dataclass(frozen=True)
class Row:
    modules: int
    segments: int
    expansion_breaks: int
    walkways: int
    occupied_m: float


def row_of(modules, along_m, gap_m, allowance):
    """Real length of a row of modules split into rail segments."""
    if modules <= 0:
        return Row(0, 0, 0, 0, 0.0)
    per_segment = max(1, int((allowance.rail_segment_max_m + gap_m) / (along_m + gap_m) + TOLERANCE))
    segments = math.ceil(modules / per_segment)
    walkways = min(allowance.walkway_count, segments - 1)
    breaks = segments - 1 - walkways
    occupied = (modules * along_m + (modules - 1) * gap_m
                + breaks * max(0.0, allowance.expansion_break_gap_m - gap_m)
                + walkways * max(0.0, allowance.walkway_width_m - gap_m))
    return Row(modules, segments, breaks, walkways, occupied)


def longest_row(length_m, along_m, gap_m, allowance, extra_removed=0):
    """Largest row that fits, minus any positions removed by hand."""
    usable = length_m - 2 * allowance.end_clearance_min_m
    modules = max(0, int((length_m + gap_m) / (along_m + gap_m) + TOLERANCE))
    while modules and row_of(modules, along_m, gap_m, allowance).occupied_m > usable + TOLERANCE:
        modules -= 1
    return row_of(max(0, modules - extra_removed), along_m, gap_m, allowance)
