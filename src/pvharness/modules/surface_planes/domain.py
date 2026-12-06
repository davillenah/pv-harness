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
    monthly_ratio: tuple = ()  # irradiation of the field over that of the reference plane, month by month


def monthly(months, plane):
    found = []
    for month in months:
        day = hourly.mean_day(month, plane)
        found.append(float(day.irradiance.sum()) * day.step_h)
    return found


def run(months, reference, areas):
    base = monthly(months, reference)
    days = [month["days"] for month in months]

    def yearly(values):
        return sum(v * n for v, n in zip(values, days))

    found, weighted = [], [0.0] * len(months)
    for area in areas:
        tilt, azimuth = area.get("tilt_deg", reference.tilt_deg), area.get("azimuth_deg", reference.azimuth_deg)
        own = monthly(months, hourly.Plane(reference.latitude_deg, tilt, azimuth, reference.albedo))
        weighted = [total + area["kwp"] * value for total, value in zip(weighted, own)]
        found.append(Surface(area["name"], tilt, azimuth, area["kwp"], yearly(own) / yearly(base)))
    power = sum(s.kwp for s in found)
    if power <= 0:
        raise SelectionError("surface-planes: no surface holds any module")
    ratios = tuple(total / power / value for total, value in zip(weighted, base))
    return Study(tuple(found), (1 - sum(s.kwp * s.ratio for s in found) / power) * 100, ratios)
