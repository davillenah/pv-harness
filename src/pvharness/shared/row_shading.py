"""Direct irradiation lost because a row shades the one behind it. Pure functions.

Long parallel rows on a horizontal surface, one module in depth. Geometric loss of beam irradiation only: the
electrical effect of partial shade and the diffuse irradiation hidden by the rows are not included.
"""
import math

import numpy as np

from pvharness.shared import hourly


def shaded_fraction(sun_up, sun_facing, slope_length_m, tilt_deg, pitch_m):
    """Part of the slope of a rear row in the shadow of the row in front."""
    up, facing = np.asarray(sun_up, dtype=float), np.asarray(sun_facing, dtype=float)
    tilt = math.radians(tilt_deg)
    front = (up > 0) & (facing > 0)  # with the sun behind the rows none shades the face of another
    slope = np.where(front, up / np.where(front, facing, 1.0), 0.0)  # tangent of the profile angle
    reach = math.sin(tilt) + slope * math.cos(tilt)
    lit = np.where(front & (reach > 0), slope * pitch_m / np.where(reach > 0, slope_length_m * reach, 1.0), 1.0)
    return np.clip(1.0 - lit, 0.0, 1.0)


def annual_loss_pct(months, plane, slope_length_m, pitch_m, rows):
    """Share of the annual in-plane irradiation of the whole field. The front row is never shaded."""
    if rows < 2:
        return 0.0
    lost = total = 0.0
    for month in months:
        day = hourly.mean_day(month, plane)
        fraction = shaded_fraction(day.sun_up, day.sun_facing, slope_length_m, plane.tilt_deg, pitch_m)
        lost += float((day.beam * fraction).sum()) * month["days"]
        total += float(day.irradiance.sum()) * month["days"]
    return lost / total * (rows - 1) / rows * 100
