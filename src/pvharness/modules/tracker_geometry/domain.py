"""Geometry of horizontal single-axis trackers. Pure functions: no files, no formatting.

Sources (knowledge/research/, R-014 and R-016): the true-tracking angle of a horizontal axis is the one of
Marion and Dobos (NREL/TP-6A20-58891, Eq. 8); backtracking follows the rule of the pvlib implementation of Anderson
and Mikofski (NREL/TP-5K00-76626). The axis is horizontal and the ground is flat: no cross-axis slope.
"""
import math
from dataclasses import dataclass

from pvharness.core.errors import ParameterError
from pvharness.shared import solar_geometry, tracker as axis

SOLSTICE_DECLINATION_DEG = 23.45  # same value as the row spacing of fixed rows
DAY_DECLINATIONS = (("winter", None), ("equinox", 0.0), ("summer", None))
HOUR_DEGREES = 15


@dataclass(frozen=True)
class ModuleSize:
    """What the geometry needs of the selected module."""

    length_m: float
    width_m: float
    power_w: float


@dataclass(frozen=True)
class Sun:
    zenith_deg: float
    azimuth_deg: float  # from north, clockwise


@dataclass(frozen=True)
class Tracking:
    """How the trackers rotate: gcr is the ground coverage ratio in force, given or derived from the pitch."""

    axis_azimuth_deg: float
    max_rotation_deg: float
    backtracking: bool
    gcr: float
    axis_tilt_deg: float = 0.0
    cross_slope_deg: float = 0.0


@dataclass(frozen=True)
class Rotation:
    hour: float  # solar hour from noon
    ideal_deg: float
    applied_deg: float
    backtracked: bool
    limited: bool
    surface_tilt_deg: float = 0.0
    shaded_pct: float = 0.0  # share of a row in the shade of the previous one


@dataclass(frozen=True)
class Field:
    modules_per_row: int
    modules_per_tracker: int
    collector_width_m: float
    pitch_m: float
    gcr: float
    tracker_length_m: float
    trackers_per_line: int
    lines: int
    count: int
    kwp: float


def sun_position(latitude_deg, declination_deg, hour):
    """Solar zenith and azimuth at a solar hour from noon (positive in the afternoon)."""
    east, north, up = solar_geometry.sun_components(latitude_deg, declination_deg, hour * HOUR_DEGREES)
    return Sun(math.degrees(math.acos(max(-1.0, min(1.0, up)))), math.degrees(math.atan2(east, north)) % 360)


def components(sun):
    """East, north and up components of the sun direction."""
    zenith, bearing = math.radians(sun.zenith_deg), math.radians(sun.azimuth_deg)
    return math.sin(zenith) * math.sin(bearing), math.sin(zenith) * math.cos(bearing), math.cos(zenith)


def ideal_rotation(sun, axis_azimuth_deg, axis_tilt_deg=0.0):
    """Rotation that points the module at the sun, right-handed about the axis direction (Marion and Dobos).

    With an axis azimuth of 180 degrees and no tilt a positive rotation faces west and a negative one faces east.
    """
    return float(axis.ideal_rotation(*components(sun), axis_azimuth_deg, axis_tilt_deg))


def backtrack(ideal_deg, gcr, cross_slope_deg=0.0):
    """Rotation moved away from the sun just enough that a row does not shade the next one."""
    angle, moved = axis.backtrack(ideal_deg, gcr, cross_slope_deg)
    return float(angle), bool(moved)


def rotation_at(latitude_deg, declination_deg, hour, tracking):
    """Applied rotation, or None when the sun is below the horizon."""
    sun = sun_position(latitude_deg, declination_deg, hour)
    if sun.zenith_deg >= 90:
        return None
    east, north, up = components(sun)
    ideal, applied, moved, free = axis.rotation(east, north, up, tracking.axis_azimuth_deg, tracking.axis_tilt_deg,
                                                tracking.max_rotation_deg, tracking.gcr, tracking.backtracking,
                                                tracking.cross_slope_deg)
    limited = abs(float(free)) > tracking.max_rotation_deg
    shade = axis.shaded_fraction(ideal, applied, tracking.gcr, tracking.cross_slope_deg)
    return Rotation(hour, float(ideal), float(applied), bool(moved), limited,
                    float(axis.surface_tilt(applied, tracking.axis_tilt_deg)), float(shade) * 100)


def day_rotations(latitude_deg, declination_deg, tracking, hours):
    """Rotation of every given solar hour at which the sun is up."""
    found = (rotation_at(latitude_deg, declination_deg, hour, tracking) for hour in hours)
    return [item for item in found if item is not None]


@dataclass(frozen=True)
class BlockResult:
    name: str
    trackers: int
    axis_slope_pct: float
    axis_tilt_deg: float
    cross_slope_deg: float
    axis_ok: bool
    cross_ok: bool
    backtracked_hours: int  # hours of the winter design day with backtracking
    max_shaded_pct: float  # largest share of a row in shade on the winter design day


def terrain_blocks(terrain, tracking, latitude_deg, hours):
    """Each block follows its ground: the axis takes the slope along it and the backtracking the slope across it."""
    winter = day_declination("winter", latitude_deg)
    found = []
    for b in terrain.blocks:
        tilt = math.degrees(math.atan(abs(b.axis_slope_pct) / 100))
        own = Tracking(tracking.axis_azimuth_deg if b.axis_slope_pct >= 0 else (tracking.axis_azimuth_deg + 180) % 360,
                       tracking.max_rotation_deg, tracking.backtracking, tracking.gcr, tilt, b.cross_slope_deg)
        day = day_rotations(latitude_deg, winter, own, hours)
        found.append(BlockResult(b.name, b.trackers, b.axis_slope_pct, tilt, b.cross_slope_deg,
                                 abs(b.axis_slope_pct) <= terrain.max_axis_slope_pct + 1e-9,
                                 abs(b.cross_slope_deg) <= terrain.max_cross_slope_deg + 1e-9,
                                 sum(1 for r in day if r.backtracked), max((r.shaded_pct for r in day), default=0.0)))
    return tuple(found)


def day_declination(day, latitude_deg):
    southern = latitude_deg < 0
    return {"equinox": 0.0,
            "winter": SOLSTICE_DECLINATION_DEG if southern else -SOLSTICE_DECLINATION_DEG,
            "summer": -SOLSTICE_DECLINATION_DEG if southern else SOLSTICE_DECLINATION_DEG}[day]


def collector_width(candidate, orientation, across, gap_m):
    """Width of the collector across the axis: one or more modules side by side, with their gap."""
    _, side = orientation.sides(candidate)
    return across * side + (across - 1) * gap_m


def pitch_and_gcr(width_m, gcr=None, pitch_m=None):
    """The ground coverage ratio is the collector width over the pitch; either one is given."""
    if (gcr is None) == (pitch_m is None):
        raise ParameterError("tracker: give either gcr or row_pitch_m")
    if gcr is not None:
        return width_m / gcr, gcr
    if pitch_m < width_m:
        raise ParameterError(f"tracker.row_pitch_m: rows would overlap, at least {width_m:.2f} m")
    return pitch_m, width_m / pitch_m


def modules_per_row(candidate, orientation, tracker):
    """Modules in one tracker row along the axis, keeping the end clearance and the drive gap."""
    along, _ = orientation.sides(candidate)
    free = tracker.tracker_length_m - 2 * tracker.end_clearance_m - tracker.drive_gap_m + tracker.module_gap_m
    return max(0, int(free / (along + tracker.module_gap_m) + 1e-9))


def field(candidate, orientation, tracker):
    width = collector_width(candidate, orientation, tracker.modules_across, tracker.module_gap_m)
    pitch, gcr = pitch_and_gcr(width, tracker.gcr, tracker.row_pitch_m)
    per_row = modules_per_row(candidate, orientation, tracker)
    per_tracker = per_row * tracker.modules_across
    lines = int((tracker.available_width_m - width) / pitch + 1e-9) + 1 if tracker.available_width_m >= width else 0
    unit = tracker.tracker_length_m + tracker.tracker_gap_m
    per_line = int((tracker.available_length_m + tracker.tracker_gap_m) / unit + 1e-9)
    count = lines * per_line * per_tracker
    return Field(per_row, per_tracker, width, pitch, gcr, tracker.tracker_length_m, per_line, lines, count,
                 count * candidate.power_w / 1000)
