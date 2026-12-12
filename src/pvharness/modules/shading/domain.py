"""Hourly ray test of every module against the obstacles, and incidence angle loss. Pure functions."""
import math
from dataclasses import dataclass

import numpy as np

from pvharness.shared.incidence import day, incidence_loss
from pvharness.shared.solar_geometry import winter_solstice_declination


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
    positions: tuple = ()  # (east, north) of every module, from the layout, when the user defined the areas

    @property
    def row_bearing(self):
        return (self.azimuth + 90) % 360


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


def module_positions(site):
    """Centres of the modules from the start of the structure (east, north): those placed, or evenly along the row."""
    if site.positions:
        return np.array(site.positions, dtype=float)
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


@dataclass(frozen=True)
class Horizon:
    """Sector of the sky an obstacle hides, seen from the centre of the generator."""
    name: str
    azimuth_deg: float  # from North, clockwise
    half_width_deg: float
    elevation_deg: float  # of its top, at its nearest point


def obstacle_horizon(obstacles, positions, height):
    """Sector hidden by each obstacle (a vertical cylinder whose top is `height` above the modules), seen from the
    centre of the modules: azimuth of its axis, half width asin(r/d) and elevation atan(h / (d − r))."""
    centre = np.asarray(positions, dtype=float).mean(axis=0)
    found = []
    for obstacle in obstacles:
        east, north = obstacle.x_m - centre[0], obstacle.y_m - centre[1]
        distance = math.hypot(east, north)
        half = 90.0 if distance <= obstacle.radius_m else math.degrees(math.asin(obstacle.radius_m / distance))
        elevation = 90.0 if distance <= obstacle.radius_m else math.degrees(math.atan2(height, distance - obstacle.radius_m))
        found.append(Horizon(obstacle.name, math.degrees(math.atan2(east, north)) % 360, half, elevation))
    return tuple(found)


def clear_distance(height, elevation_deg):
    return height / math.tan(math.radians(elevation_deg))


def run(parameters, site):
    days = [(day(site, m, parameters.min_cos_zenith), m["days"]) for m in site.months]
    elevation = 90 - abs(site.latitude - winter_solstice_declination(site.latitude))
    low = elevation - parameters.low_sun_margin_deg
    distances = tuple((h, clear_distance(h, elevation), clear_distance(h, low))
                      for h in parameters.distance_heights_m)
    return Study({h: height_result(parameters, site, days, h) for h in parameters.heights_m},
                 incidence_loss(parameters.incidence_b0, parameters.min_cos_zenith, days),
                 elevation, distances)
