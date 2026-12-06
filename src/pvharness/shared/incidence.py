"""Hourly irradiation on a fixed plane with the sun direction, and the loss by angle of incidence. Pure functions.

``site`` is anything with ``latitude``, ``tilt``, ``azimuth`` and ``albedo``.
"""
import math
from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class Day:
    beam: np.ndarray
    diffuse: np.ndarray
    cos_incidence: np.ndarray
    cos_zenith: np.ndarray
    sun: np.ndarray


def day(site, month, min_cos):
    """Hourly irradiation on the plane for the mean day of a month, with the sun direction."""
    delta, sunset = math.radians(month["delta"]), month["ws"]
    angle = np.arange(-sunset + 7.5, sunset, 15.0)
    omega, ws = np.radians(angle), math.radians(sunset)
    a, b = 0.409 + 0.5016 * math.sin(math.radians(sunset - 60)), 0.6609 - 0.4767 * math.sin(math.radians(sunset - 60))
    diffuse_ratio = (math.pi / 24) * (np.cos(omega) - math.cos(ws)) / (math.sin(ws) - ws * math.cos(ws))
    total = diffuse_ratio * (a + b * np.cos(omega)) * month["H"]
    diffuse = diffuse_ratio * month["Hd"]
    phi = math.radians(site.latitude)
    up = np.sin(phi) * math.sin(delta) + math.cos(phi) * math.cos(delta) * np.cos(omega)
    north = math.sin(delta) * math.cos(phi) - math.cos(delta) * math.sin(phi) * np.cos(omega)
    east = -math.cos(delta) * np.sin(omega)
    tilt, azimuth = math.radians(site.tilt), math.radians(site.azimuth)
    incidence = math.sin(tilt) * (math.cos(azimuth) * north + math.sin(azimuth) * east) + math.cos(tilt) * up
    valid = (up > min_cos) & (incidence > 0)
    ratio = np.where(valid, incidence / np.maximum(up, min_cos), 0)
    on_plane = diffuse * (1 + math.cos(tilt)) / 2 + total * site.albedo * (1 - math.cos(tilt)) / 2
    return Day((total - diffuse) * ratio, on_plane, incidence, up, np.stack([east, north, up], axis=1))


def incidence_loss(b0, min_cos, days):
    """ASHRAE loss of the beam component, relative to the irradiation on the plane."""
    available = lost = 0.0
    for data, count in days:
        sunny = (data.beam > 0) & (data.cos_zenith > min_cos)
        available += (data.diffuse.sum() + data.beam[sunny].sum()) * count
        cos = np.maximum(data.cos_incidence[sunny], min_cos)
        lost += (data.beam[sunny] * np.minimum(b0 * (1 / cos - 1), 1.0)).sum() * count  # never below zero light
    return float(lost / available * 100)
