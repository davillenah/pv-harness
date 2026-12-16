"""Design parameters of the tracker geometry. See docs/design-parameters.md."""
import math
from dataclasses import dataclass

from pvharness.core.errors import ParameterError
from pvharness.core.parameters import ParameterReader
from pvharness.shared.orientation import ORIENTATIONS

DAYS = ("winter", "equinox", "summer")
STOW_DIRECTIONS = ("east", "west")  # the side a stowed tracker faces; never assumed, never deduced from the angle


@dataclass(frozen=True)
class Parameters:
    axis_azimuth_deg: float
    max_rotation_deg: float
    backtracking: bool
    gcr: object  # exactly one of gcr and row_pitch_m is given
    row_pitch_m: object
    orientation: str
    modules_across: int
    module_gap_m: float
    tracker_length_m: float
    end_clearance_m: float
    drive_gap_m: float
    tracker_gap_m: float
    available_length_m: float
    available_width_m: float
    stow_angle_deg: object
    axis_tilt_deg: float
    cross_axis_slope_deg: float
    design_wind_speed_m_s: object
    stow_rated_wind_speed_m_s: object
    operating_wind_limit_m_s: object
    hours: tuple
    text: dict
    stow_direction: object = None  # "east" or "west": declared by the project, with the stow angle it belongs to
    terrain: object = None  # Terrain: blocks of trackers that follow the ground, or None on flat ground


@dataclass(frozen=True)
class Block:
    name: str
    trackers: int
    axis_slope_pct: float  # slope of the ground along the axis, positive uphill towards the axis azimuth
    cross_slope_deg: float  # slope of the ground across the axis


@dataclass(frozen=True)
class Terrain:
    blocks: tuple
    max_axis_slope_pct: float  # what the tracker admits, declared by its manufacturer
    max_cross_slope_deg: float
    source: str


def _terrain(root):
    if root.raw("terrain", None) is None:
        return None
    reader = root.section("terrain")
    blocks = tuple(Block(b.text("name"), b.integer("trackers", 1), b.number("axis_slope_pct", -50, 50),
                         b.number("cross_slope_deg", -20, 20)) for b in reader.items("blocks"))
    if not blocks or len({b.name for b in blocks}) != len(blocks):
        raise ParameterError("tracker-geometry.terrain.blocks: at least one block, each with its own name")
    source = str(reader.raw("source", "")).strip()
    if not source:
        raise ParameterError("tracker-geometry.terrain.source: say where the admissible slopes come from")
    return Terrain(blocks, reader.number("max_axis_slope_pct", 0, 50), reader.number("max_cross_slope_deg", 0, 20),
                   source)


def _hours(reader):
    try:
        hours = tuple(float(h) for h in reader.raw("hours", [-6, -5, -4, -3, -2, -1, 0, 1, 2, 3, 4, 5, 6]))
    except (TypeError, ValueError) as error:
        raise ParameterError("tracker-geometry.hours: a list of solar hours from noon") from error
    if not hours or any(not -12 <= h <= 12 for h in hours):
        raise ParameterError("tracker-geometry.hours: solar hours from noon between -12 and 12")
    return hours


def _optional(root, key):
    return None if root.raw(key, None) is None else root.number(key, 0, 100)


def _stow_direction(root, stow, axis_azimuth_deg):
    """The declared side of the stow position, or None. It is data of the project: it is not assumed or deduced."""
    if root.raw("stow_direction", None) is None:
        return None
    if stow is None:
        raise ParameterError("tracker-geometry.stow_direction: a direction needs the stow_angle_deg it belongs to")
    direction = root.text("stow_direction")
    if direction not in STOW_DIRECTIONS:
        raise ParameterError(f"tracker-geometry.stow_direction: use one of {', '.join(STOW_DIRECTIONS)}")
    if abs(math.cos(math.radians(axis_azimuth_deg))) < 1e-6:
        raise ParameterError("tracker-geometry.stow_direction: a tracker with an east-west axis faces north or south, "
                             "so east or west names no side")
    return direction


def parse(raw):
    root = ParameterReader(raw, "tracker-geometry")
    pitch, gcr = root.raw("row_pitch_m", None), root.raw("gcr", None)
    if (pitch is None) == (gcr is None):
        raise ParameterError("tracker-geometry: give either gcr or row_pitch_m")
    orientation = root.text("orientation")
    if orientation not in {o.name.lower() for o in ORIENTATIONS}:
        raise ParameterError(f"tracker-geometry.orientation: must be one of {[o.name.lower() for o in ORIENTATIONS]}")
    backtracking = root.raw("backtracking")
    if not isinstance(backtracking, bool):
        raise ParameterError("tracker-geometry.backtracking: true or false")
    stow = root.raw("stow_angle_deg", None)
    return Parameters(
        root.number("axis_azimuth_deg", 0, 360) % 360, root.number("max_rotation_deg", 30, 90), backtracking,
        None if gcr is None else root.number("gcr", 0.05, 1), None if pitch is None else root.number("row_pitch_m", 0.5, 100),
        orientation, root.integer("modules_across", 1, 4), root.number("module_gap_m", 0, 1),
        root.number("tracker_length_m", 1, 300), root.number("end_clearance_m", 0, 20), root.number("drive_gap_m", 0, 10),
        root.number("tracker_gap_m", 0, 50), root.number("available_length_m", 1), root.number("available_width_m", 1),
        None if stow is None else root.number("stow_angle_deg", 0, 90),
        root.number("axis_tilt_deg", 0, 30, default=0.0), root.number("cross_axis_slope_deg", -20, 20, default=0.0),
        _optional(root, "design_wind_speed_m_s"), _optional(root, "stow_rated_wind_speed_m_s"),
        _optional(root, "operating_wind_limit_m_s"), _hours(root), root.raw("output_text", {}),
        _stow_direction(root, stow, root.number("axis_azimuth_deg", 0, 360) % 360), _terrain(root))
