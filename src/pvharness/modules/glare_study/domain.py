"""Reflected sun direction of a fixed module plane, minute by minute over a year. Pure: numbers in, numbers out."""
import math
from dataclasses import dataclass

import numpy as np

from pvharness.shared import solar_geometry

DAYS_PER_MONTH = (31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31)


@dataclass(frozen=True)
class Exposure:
    name: str
    minutes: float
    days: int
    months: tuple  # months (1-12) with any glare
    first_hour: object  # earliest and latest solar time with glare, hours; None without glare
    last_hour: object
    longest_minutes: float  # longest daily duration


def unit(bearing_deg, elevation_deg):
    """East, north and up components of a direction given by bearing (from north, clockwise) and elevation."""
    b, e = math.radians(bearing_deg), math.radians(elevation_deg)
    return np.array([math.sin(b) * math.cos(e), math.cos(b) * math.cos(e), math.sin(e)])


def normal(tilt_deg, azimuth_deg):
    t, a = math.radians(tilt_deg), math.radians(azimuth_deg)
    return np.array([math.sin(t) * math.sin(a), math.sin(t) * math.cos(a), math.cos(t)])


def reflected(sun, n):
    """Direction of the reflected beam (rows of east, north, up) for sun directions on the lit side of the plane."""
    return 2 * (sun @ n)[:, None] * n - sun


def exposure(receptor, latitude_deg, n, tolerance_deg, step_minutes):
    hours = np.arange(0, 24, step_minutes / 60) + step_minutes / 120
    target, limit = unit(receptor.bearing_deg, receptor.elevation_deg), math.cos(math.radians(tolerance_deg))
    minutes, days, months, first, last, longest = 0.0, 0, set(), None, None, 0.0
    day = 0
    for month, count in enumerate(DAYS_PER_MONTH, 1):
        for _ in range(count):
            day += 1
            east, north, up = solar_geometry.sun_components(latitude_deg, solar_geometry.declination(day),
                                                            15 * (hours - 12))
            sun = np.column_stack([east, north, up])
            lit = (up > 0) & (sun @ n > 0)
            hit = lit & (reflected(sun, n) @ target >= limit)
            if hit.any():
                daily = float(hit.sum() * step_minutes)
                minutes, days, longest = minutes + daily, days + 1, max(longest, daily)
                months.add(month)
                first = float(min(first, hours[hit][0]) if first is not None else hours[hit][0])
                last = float(max(last, hours[hit][-1]) if last is not None else hours[hit][-1])
    return Exposure(receptor.name, minutes, days, tuple(sorted(months)), first, last, longest)


def run(p, latitude_deg, tilt_deg, azimuth_deg):
    n = normal(tilt_deg, azimuth_deg)
    return tuple(exposure(r, latitude_deg, n, p.tolerance_deg, p.step_minutes) for r in p.receptors)
