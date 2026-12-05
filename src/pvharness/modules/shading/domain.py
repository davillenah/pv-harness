"""Hourly ray test of every module against the obstacles, and incidence angle loss. Pure functions."""
import math
from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class Site:
    """Generator geometry and monthly solar data received from earlier studies."""

    latitude: float
    tilt: float
    azimuth: float
    albedo: float
    months: tuple
    module_count: int
    occupied_m: float
    structure_length_m: float

    @property
    def row_bearing(self):
        return (self.azimuth + 90) % 360


@dataclass(frozen=True)
class Day:
    beam: np.ndarray
    diffuse: np.ndarray
    cos_incidence: np.ndarray
    cos_zenith: np.ndarray
    sun: np.ndarray


@dataclass(frozen=True)
class HeightResult:
    height_m: float
    loss_pct: float
    affected: int
    last_module: int
    by_group: tuple


@dataclass(frozen=True)
class Study:
    heights: dict
    incidence_pct: float
    winter_elevation: float
    distances: tuple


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


def module_positions(site):
    """Centres of the modules along the row, from the start of the structure (east, north)."""
    start = (site.structure_length_m - site.occupied_m) / 2
    along = start + (np.arange(site.module_count) + 0.5) * site.occupied_m / site.module_count
    bearing = math.radians(site.row_bearing)
    return np.outer(along, [math.sin(bearing), math.cos(bearing)])


def shaded(positions, sun, obstacles, height):
    """True for every module whose ray towards the sun enters an obstacle below its top."""
    horizontal = sun[0] ** 2 + sun[1] ** 2
    hit = np.zeros(len(positions), dtype=bool)
    if horizontal < 1e-9:
        return hit
    for obstacle in obstacles:
        offset = positions - np.array([obstacle.x_m, obstacle.y_m])
        b = 2 * (offset @ sun[:2])
        c = (offset ** 2).sum(axis=1) - obstacle.radius_m ** 2
        disc = b * b - 4 * horizontal * c
        root = np.sqrt(np.maximum(disc, 0))
        leaves = (-b + root) / (2 * horizontal)
        enters = np.maximum((-b - root) / (2 * horizontal), 0)
        hit |= (disc >= 0) & (leaves > 0) & (enters * sun[2] <= height)  # enters runs along the unit sun vector
    return hit


def height_result(parameters, site, days, height):
    positions = module_positions(site)
    available, lost = 0.0, np.zeros(site.module_count)
    for data, count in days:
        for i in range(len(data.beam)):
            direct = data.beam[i] if data.cos_zenith[i] > parameters.min_cos_zenith else 0.0
            if direct <= 0:
                available += data.diffuse[i] * count
                continue
            available += (direct + data.diffuse[i]) * count
            lost[shaded(positions, data.sun[i], parameters.obstacles, height)] += direct * count
    groups = np.array_split(np.arange(site.module_count), min(parameters.groups, site.module_count))
    affected = np.nonzero(lost)[0]
    return HeightResult(height, float(lost.sum() / (available * site.module_count) * 100), len(affected),
                        int(affected.max() + 1) if len(affected) else 0,
                        tuple(float(lost[g].sum() / (available * len(g)) * 100) for g in groups))


def incidence_loss(parameters, days):
    """ASHRAE loss of the beam component, relative to the irradiation on the plane."""
    available = lost = 0.0
    for data, count in days:
        sunny = (data.beam > 0) & (data.cos_zenith > parameters.min_cos_zenith)
        available += (data.diffuse.sum() + data.beam[sunny].sum()) * count
        cos = np.maximum(data.cos_incidence[sunny], parameters.min_cos_zenith)
        lost += (data.beam[sunny] * parameters.incidence_b0 * (1 / cos - 1)).sum() * count
    return float(lost / available * 100)


def clear_distance(height, elevation_deg):
    return height / math.tan(math.radians(elevation_deg))


def run(parameters, site):
    days = [(day(site, m, parameters.min_cos_zenith), m["days"]) for m in site.months]
    elevation = 90 - abs(site.latitude - parameters.winter_declination_deg)
    low = elevation - parameters.low_sun_margin_deg
    distances = tuple((h, clear_distance(h, elevation), clear_distance(h, low))
                      for h in parameters.distance_heights_m)
    return Study({h: height_result(parameters, site, days, h) for h in parameters.heights_m},
                 incidence_loss(parameters, days), elevation, distances)
