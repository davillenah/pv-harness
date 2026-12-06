"""Yearly irradiation on every surface relative to the reference plane, weighted by installed power. Pure functions.

The same hourly profile is used for every plane, so only the ratio between planes is taken from it.
"""
from dataclasses import dataclass

from pvharness.core.errors import SelectionError
from pvharness.shared import hourly


@dataclass(frozen=True)
class Surface:
    name: str
    tilt_deg: float
    azimuth_deg: float
    kwp: float
    ratio: float  # yearly irradiation on its plane over that on the reference plane


@dataclass(frozen=True)
class Study:
    surfaces: tuple
    loss_pct: float  # negative when the other planes receive more than the reference one


def yearly(months, plane):
    total = 0.0
    for month in months:
        day = hourly.mean_day(month, plane)
        total += float(day.irradiance.sum()) * day.step_h * month["days"]
    return total


def run(months, reference, areas):
    base = yearly(months, reference)
    found = []
    for area in areas:
        tilt, azimuth = area.get("tilt_deg", reference.tilt_deg), area.get("azimuth_deg", reference.azimuth_deg)
        plane = hourly.Plane(reference.latitude_deg, tilt, azimuth, reference.albedo)
        found.append(Surface(area["name"], tilt, azimuth, area["kwp"], yearly(months, plane) / base))
    power = sum(s.kwp for s in found)
    if power <= 0:
        raise SelectionError("surface-planes: no surface holds any module")
    return Study(tuple(found), (1 - sum(s.kwp * s.ratio for s in found) / power) * 100)
