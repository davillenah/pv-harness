"""Solar geometry shared by every study that needs the position of the sun. Pure: numbers in, numbers out.

The sun direction is given as east, north and up components (unit vector). Memos interpret it: a shading study
turns it into an elevation, a tracker into a rotation, a row-spacing rule into a shadow length. What to conclude from
it stays in the module.
"""
import math

import numpy as np


SOLSTICE_DECLINATION_DEG = 23.45


def winter_solstice_declination(latitude_deg):
    """Declination of the winter solstice of the hemisphere of the site: the Sun is lowest at noon."""
    return -SOLSTICE_DECLINATION_DEG if latitude_deg >= 0 else SOLSTICE_DECLINATION_DEG


def declination(day_number):
    """Cooper (1969), degrees."""
    return 23.45 * math.sin(np.radians(360.0 * (284 + day_number) / 365.0))


def sun_components(latitude_deg, declination_deg, hour_angle_deg):
    """East, north and up components of the sun direction. Positive hour angles are in the afternoon.

    The hour angle may be a number or an array; the result has the same shape.
    """
    phi, delta = math.radians(latitude_deg), math.radians(declination_deg)
    omega = math.radians(hour_angle_deg) if np.ndim(hour_angle_deg) == 0 else np.radians(hour_angle_deg)
    sin, cos = (math.sin, math.cos) if np.ndim(hour_angle_deg) == 0 else (np.sin, np.cos)
    up = math.sin(phi) * math.sin(delta) + math.cos(phi) * math.cos(delta) * cos(omega)
    east = -math.cos(delta) * sin(omega)
    north = math.cos(phi) * math.sin(delta) - math.sin(phi) * math.cos(delta) * cos(omega)
    return east, north, up
