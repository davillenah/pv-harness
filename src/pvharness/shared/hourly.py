"""Mean hourly irradiance on the module plane for one month (Collares-Pereira and Rabl profile)."""
import math
from dataclasses import dataclass

import numpy as np

SAMPLES = 241
MINIMUM_COSINE = 0.05


@dataclass(frozen=True)
class Plane:
    latitude_deg: float
    tilt_deg: float
    azimuth_deg: float
    albedo: float


@dataclass(frozen=True)
class Day:
    """Hour angle in degrees, in-plane irradiance in kW/m2 and duration of one step in hours."""

    hour_angle: object
    irradiance: object
    step_h: float
    beam: object = None  # part of the irradiance that comes straight from the sun
    sun_up: object = None  # sine of the solar altitude
    sun_facing: object = None  # horizontal component of the sun direction towards the azimuth of the plane


def mean_day(month, plane):
    """``month`` holds ``delta`` and ``ws`` in degrees and daily ``H`` and ``Hd`` in kWh/m2."""
    declination, sunset = month["delta"], month["ws"]
    omega = np.linspace(-sunset, sunset, SAMPLES)
    a = 0.409 + 0.5016 * math.sin(math.radians(sunset - 60))
    b = 0.6609 - 0.4767 * math.sin(math.radians(sunset - 60))
    denominator = math.sin(math.radians(sunset)) - math.pi * sunset / 180 * math.cos(math.radians(sunset))
    diffuse_ratio = (math.pi / 24) * (np.cos(np.radians(omega)) - math.cos(math.radians(sunset))) / denominator
    total = diffuse_ratio * (a + b * np.cos(np.radians(omega))) * month["H"]
    diffuse = diffuse_ratio * month["Hd"]
    phi, delta, w = math.radians(plane.latitude_deg), math.radians(declination), np.radians(omega)
    zenith = np.sin(phi) * math.sin(delta) + math.cos(phi) * math.cos(delta) * np.cos(w)
    north = math.sin(delta) * math.cos(phi) - math.cos(delta) * math.sin(phi) * np.cos(w)
    east = -math.cos(delta) * np.sin(w)
    tilt, azimuth = math.radians(plane.tilt_deg), math.radians(plane.azimuth_deg)
    incidence = math.sin(tilt) * (math.cos(azimuth) * north + math.sin(azimuth) * east) + math.cos(tilt) * zenith
    lit = (zenith > MINIMUM_COSINE) & (incidence > 0)
    beam_ratio = np.where(lit, incidence / np.maximum(zenith, MINIMUM_COSINE), 0)
    beam = (total - diffuse) * beam_ratio
    facing = math.cos(azimuth) * north + math.sin(azimuth) * east
    on_plane = (beam + diffuse * (1 + math.cos(tilt)) / 2
                + total * plane.albedo * (1 - math.cos(tilt)) / 2)
    return Day(omega, on_plane, (omega[1] - omega[0]) / 15.0, beam, zenith, facing)
