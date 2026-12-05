"""Distance between tilted rows on a horizontal surface. Pure functions.

The pitch is given by the project, or follows from the hours around solar noon of the winter solstice during which
no row may shade the next one.
"""
import math
from dataclasses import dataclass

from pvharness.core.errors import ParameterError

SOLSTICE_DECLINATION_DEG = 23.45
DEGREES_PER_HOUR = 15


@dataclass(frozen=True)
class Spacing:
    pitch_m: object = None
    no_shade_hours: object = None
    latitude: object = None
    azimuth: object = None  # from north, of the surface of the modules


def parse(reader):
    pitch, hours = reader.raw("pitch_m", None), reader.raw("no_shade_hours", None)
    if (pitch is None) == (hours is None):
        raise ParameterError("row_spacing: give either pitch_m or no_shade_hours")
    if pitch is not None:
        return Spacing(pitch_m=reader.number("pitch_m", 0.1, 100))
    return Spacing(no_shade_hours=reader.number("no_shade_hours", 0, 6))


def shadow_reach(latitude, azimuth, hour):
    """Length of shadow behind a row, per metre of height, at a solar hour from noon of the winter solstice."""
    phi = math.radians(latitude)
    delta = math.radians(-SOLSTICE_DECLINATION_DEG if latitude >= 0 else SOLSTICE_DECLINATION_DEG)
    angle = math.radians(hour * DEGREES_PER_HOUR)
    up = math.sin(phi) * math.sin(delta) + math.cos(phi) * math.cos(delta) * math.cos(angle)
    if up <= 0:
        raise ParameterError(f"row_spacing.no_shade_hours: the sun is below the horizon {abs(hour)} h from noon")
    east = -math.cos(delta) * math.sin(angle)
    north = math.cos(phi) * math.sin(delta) - math.sin(phi) * math.cos(delta) * math.cos(angle)
    facing = math.radians(azimuth)
    return max(0.0, (east * math.sin(facing) + north * math.cos(facing)) / up)


def pitch(spacing, slope_length_m, tilt_deg, gap_m):
    """From the front edge of a row to the front edge of the next one."""
    depth = slope_length_m * math.cos(math.radians(tilt_deg))
    if spacing.pitch_m is not None:
        if spacing.pitch_m < depth + gap_m:
            raise ParameterError(f"row_spacing.pitch_m: rows would overlap, at least {depth + gap_m:.2f} m")
        return spacing.pitch_m
    if spacing.latitude is None or spacing.azimuth is None:
        raise ParameterError("row_spacing.no_shade_hours: the site latitude and the azimuth are needed")
    height = slope_length_m * math.sin(math.radians(tilt_deg))
    reach = max(shadow_reach(spacing.latitude, spacing.azimuth, sign * spacing.no_shade_hours) for sign in (-1, 1))
    return max(depth + gap_m, depth + height * reach)
