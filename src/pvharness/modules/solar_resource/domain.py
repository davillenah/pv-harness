"""Solar geometry and irradiation model. Pure functions: no files, no formatting.

Conventions
  - Latitude is negative in the southern hemisphere.
  - Array azimuth: degrees from geographic north, clockwise (N=0, E=90, S=180, W=270).
"""
import math
from dataclasses import dataclass

import numpy as np

from pvharness.core.errors import ParameterError
from pvharness.shared.solar_geometry import declination

MONTHS = 12
DAYS_PER_YEAR = 365


@dataclass(frozen=True)
class MonthBasics:
    day_number: int
    declination: float
    sunset_angle: float
    extraterrestrial: float
    ghi: float
    clearness: float
    diffuse_fraction: float
    diffuse: float


@dataclass(frozen=True)
class PlaneIrradiation:
    total: float
    beam: float
    sky: float
    ground: float


@dataclass(frozen=True)
class MonthResult:
    basics: MonthBasics
    day_length: float
    beam_horizontal: float
    beam_factor: float
    beam_factor_closed: float
    plane: PlaneIrradiation
    plane_closed_total: float
    beam_normal: float = 0.0  # daily direct normal irradiation, kWh/m2.day

    @property
    def transposition_factor(self):
        return self.plane.total / self.basics.ghi


def surface_azimuth(azimuth):
    """Duffie and Beckman surface azimuth (zero due south, east negative, west positive) from the azimuth from North."""
    gamma = (azimuth - 180) % 360
    return gamma - 360 if gamma > 180 else gamma


# Day numbers of the critical dates: summer and winter solstice and the two equinoxes of the southern hemisphere
# are the same dates as the northern ones with the seasons swapped; the table lists them by date.
CRITICAL_DATES = (("dec_solstice", 355), ("mar_equinox", 80), ("jun_solstice", 172), ("sep_equinox", 264))


@dataclass(frozen=True)
class CriticalDate:
    key: str
    declination: float
    noon_altitude: float
    sunrise_h: float  # local standard time, hours
    sunset_h: float
    day_length_h: float


def equation_of_time_min(day_number):
    """Spencer (1971), minutes."""
    b = math.radians(360.0 * (day_number - 1) / 365.0)
    return 229.18 * (0.000075 + 0.001868 * math.cos(b) - 0.032077 * math.sin(b)
                     - 0.014615 * math.cos(2 * b) - 0.04089 * math.sin(2 * b))


def critical_dates(latitude, longitude, standard_meridian):
    """Sun at solar noon, sunrise and sunset, in local standard time, on the solstices and the equinoxes."""
    rows = []
    for key, n in CRITICAL_DATES:
        dec = declination(n)
        ws = sunset_angle(latitude, dec)
        noon = 12.0 - (longitude - standard_meridian) / 15.0 - equation_of_time_min(n) / 60.0
        half = ws / 15.0
        rows.append(CriticalDate(key, dec, 90.0 - abs(latitude - dec), noon - half, noon + half, 2 * half))
    return tuple(rows)


def sunset_angle(latitude, dec):
    cosine = -math.tan(np.radians(latitude)) * math.tan(np.radians(dec))
    return math.degrees(math.acos(min(1.0, max(-1.0, cosine))))


def extraterrestrial(day_number, latitude, dec, ws, solar_constant_kw):
    """Daily extraterrestrial irradiation on a horizontal plane, kWh/m2.day."""
    rad = np.radians
    return (24 * solar_constant_kw / math.pi) * (1 + 0.033 * math.cos(rad(360.0 * day_number / 365.0))) * (
        math.cos(rad(dec)) * math.cos(rad(latitude)) * math.sin(rad(ws))
        + math.pi * ws / 180.0 * math.sin(rad(dec)) * math.sin(rad(latitude)))


def diffuse_fraction(ws, clearness):
    """Collares-Pereira and Rabl (1979)."""
    return 0.775 + 0.00606 * (ws - 90) - (0.505 + 0.00455 * (ws - 90)) * math.cos(np.radians(115 * clearness - 103))


def closed_form_beam_factor(latitude, tilt, dec, ws):
    """Closed-form beam factor of a plane facing the equator (north in the south, south in the north)."""
    rad = np.radians
    tilted = latitude - tilt if latitude >= 0 else latitude + tilt
    cos_ws = min(1.0, max(-1.0, -math.tan(rad(tilted)) * math.tan(rad(dec))))
    plane_ws = min(ws, math.degrees(math.acos(cos_ws)))
    numerator = (math.cos(rad(tilted)) * math.cos(rad(dec)) * math.sin(rad(plane_ws))
                 + math.pi * plane_ws / 180 * math.sin(rad(tilted)) * math.sin(rad(dec)))
    denominator = (math.cos(rad(latitude)) * math.cos(rad(dec)) * math.sin(rad(ws))
                   + math.pi * ws / 180 * math.sin(rad(latitude)) * math.sin(rad(dec)))
    return numerator / denominator


def _hourly(ghi, diffuse, latitude, dec, ws, points):
    """Hour angles, their step and the hourly global, diffuse and beam shares of the day (Collares-Pereira and Rabl,
    Liu and Jordan), with the cosine of the zenith angle at each hour."""
    rad = np.radians
    hour = np.linspace(-ws, ws, points)
    a = 0.409 + 0.5016 * math.sin(rad(ws - 60))
    b = 0.6609 - 0.4767 * math.sin(rad(ws - 60))
    denominator = math.sin(rad(ws)) - math.pi * ws / 180 * math.cos(rad(ws))
    diffuse_ratio = (math.pi / 24) * (np.cos(rad(hour)) - math.cos(rad(ws))) / denominator
    hourly_global = diffuse_ratio * (a + b * np.cos(rad(hour))) * ghi
    hourly_diffuse = diffuse_ratio * diffuse
    lat_r, dec_r = rad(latitude), rad(dec)
    cos_zenith = np.sin(lat_r) * math.sin(dec_r) + math.cos(lat_r) * math.cos(dec_r) * np.cos(rad(hour))
    return hour, hour[1] - hour[0], hourly_global, hourly_diffuse, hourly_global - hourly_diffuse, cos_zenith


def beam_normal(ghi, diffuse, latitude, dec, ws, points, min_cos_zenith):
    """Daily direct normal irradiation, kWh/m2.day: the hourly beam on the horizontal divided by the cosine of the
    zenith angle (DNI = (GHI - DHI) / cos z), over the hours with the sun above ``min_cos_zenith``."""
    _, step, _, _, hourly_beam, cos_zenith = _hourly(ghi, diffuse, latitude, dec, ws, points)
    lit = cos_zenith > min_cos_zenith
    return float(np.sum(np.where(lit, hourly_beam / np.maximum(cos_zenith, min_cos_zenith), 0.0)) * step / 15.0)


def plane_irradiation(ghi, diffuse, latitude, dec, ws, plane, points, min_cos_zenith):
    """Daily irradiation on a tilted plane: Liu and Jordan isotropic model with hourly beam factor."""
    rad = np.radians
    hour, step, hourly_global, hourly_diffuse, hourly_beam, cos_zenith = _hourly(ghi, diffuse, latitude, dec, ws,
                                                                                 points)
    lat_r, dec_r, hour_r = rad(latitude), rad(dec), rad(hour)
    sun_north = math.sin(dec_r) * math.cos(lat_r) - math.cos(dec_r) * math.sin(lat_r) * np.cos(hour_r)
    sun_east = -math.cos(dec_r) * np.sin(hour_r)
    tilt_r, azimuth_r = rad(plane.tilt), rad(plane.azimuth)
    cos_incidence = (np.sin(tilt_r) * (math.cos(azimuth_r) * sun_north + math.sin(azimuth_r) * sun_east)
                     + math.cos(tilt_r) * cos_zenith)
    lit = (cos_zenith > min_cos_zenith) & (cos_incidence > 0)
    beam_factor = np.where(lit, cos_incidence / np.maximum(cos_zenith, min_cos_zenith), 0.0)
    hours = step / 15.0
    beam = float(np.sum(hourly_beam * beam_factor) * hours)
    sky = float(np.sum(hourly_diffuse) * hours * (1 + math.cos(tilt_r)) / 2)
    ground = float(np.sum(hourly_global) * hours * plane.albedo * (1 - math.cos(tilt_r)) / 2)
    return PlaneIrradiation(beam + sky + ground, beam, sky, ground)


class SiteModel:
    """Irradiation model of one site. Receives its parameters, holds no global state."""

    def __init__(self, latitude, solar_constant_kw, mean_day_numbers, days_per_month, min_cos_zenith):
        self.latitude = latitude
        self.solar_constant_kw = solar_constant_kw
        self.mean_day_numbers = mean_day_numbers
        self.days = days_per_month
        self.min_cos_zenith = min_cos_zenith

    def month_basics(self, month, ghi_series):
        day = self.mean_day_numbers[month]
        dec = declination(day)
        ws = sunset_angle(self.latitude, dec)
        h0 = extraterrestrial(day, self.latitude, dec, ws, self.solar_constant_kw)
        ghi = ghi_series[month]
        if ghi <= 0 or h0 <= 0:
            raise ParameterError(f"month {month + 1}: the irradiation must be positive (global {ghi}, extraterrestrial {h0:.3f})")
        clearness = min(1.0, ghi / h0)
        fraction = min(1.0, max(0.0, diffuse_fraction(ws, clearness)))
        return MonthBasics(day, dec, ws, h0, ghi, clearness, fraction, fraction * ghi)

    def irradiation(self, basics, plane, points):
        return plane_irradiation(basics.ghi, basics.diffuse, self.latitude, basics.declination, basics.sunset_angle,
                                 plane, points, self.min_cos_zenith)

    def monthly(self, ghi_series, plane, points):
        results = []
        for month in range(MONTHS):
            basics = self.month_basics(month, ghi_series)
            beam = basics.ghi - basics.diffuse
            tilted = self.irradiation(basics, plane, points)
            closed = closed_form_beam_factor(self.latitude, plane.tilt, basics.declination, basics.sunset_angle)
            cos_tilt = math.cos(np.radians(plane.tilt))
            closed_total = (beam * closed + basics.diffuse * (1 + cos_tilt) / 2
                            + basics.ghi * plane.albedo * (1 - cos_tilt) / 2)
            normal = beam_normal(basics.ghi, basics.diffuse, self.latitude, basics.declination, basics.sunset_angle,
                                 points, self.min_cos_zenith)
            results.append(MonthResult(basics, 2 * basics.sunset_angle / 15, beam, tilted.beam / beam if beam > 0 else 0.0, closed,
                                       tilted, closed_total, normal))
        return results

    def weighted(self, values):
        """Annual daily mean weighted by the days of each month."""
        return sum(v * d for v, d in zip(values, self.days)) / sum(self.days)

    def annual(self, ghi_series, plane, points):
        total = 0
        for month in range(MONTHS):
            total += self.irradiation(self.month_basics(month, ghi_series), plane, points).total * self.days[month]
        return total / DAYS_PER_YEAR
