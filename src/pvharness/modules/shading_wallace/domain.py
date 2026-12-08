"""Yearly shading loss of a long row, computed per module group with the sky-cell method. Pure functions."""
import math
from dataclasses import dataclass

import numpy as np

from pvharness.modules.shading_wallace import sky

NEGLIGIBLE_PCT = 0.01


@dataclass(frozen=True)
class Site:
    latitude_deg: float
    azimuth_deg: float
    modules: int
    occupied_length_m: float
    structure_length_m: float
    obstacles: tuple
    ray_tracing_pct: dict


@dataclass(frozen=True)
class Height:
    height_m: float
    by_group: tuple
    loss_pct: float
    at_centre_pct: float
    ray_tracing_pct: float

    @property
    def affected_groups(self):
        return sum(value > NEGLIGIBLE_PCT for value in self.by_group)


@dataclass(frozen=True)
class Study:
    groups: tuple
    heights: dict
    table_total: float
    validation_pct: float


def row_point(site, distance_m):
    """Position (east, north) at ``distance_m`` from the start of the structure, along the row."""
    axis = math.radians((site.azimuth_deg + 90) % 360)
    return (distance_m * math.sin(axis), distance_m * math.cos(axis))


def module_groups(site, count):
    """(first, last, distance of the group centre) for each group of consecutive modules."""
    margin = (site.structure_length_m - site.occupied_length_m) / 2
    pitch = site.occupied_length_m / site.modules
    groups = []
    for members in np.array_split(np.arange(site.modules), min(count, site.modules)):
        centre = margin + (float(np.mean(members)) + 0.5) * pitch
        groups.append((int(members[0]) + 1, int(members[-1]) + 1, centre))
    return tuple(groups)


def height_result(parameters, site, cells, groups, height):
    def loss(distance):
        profile = sky.cylinder_profile(row_point(site, distance), site.obstacles, height)
        return cells.loss(profile, parameters.table)

    by_group = tuple(loss(centre) for _, _, centre in groups)
    weights = [last - first + 1 for first, last, _ in groups]
    mean = sum(v * w for v, w in zip(by_group, weights)) / site.modules
    return Height(height, by_group, mean, loss(site.structure_length_m / 2), site.ray_tracing_pct[height])


def validate(parameters):
    """Reproduces the published worked example, as evidence of the implementation."""
    check = parameters.validation
    cells = sky_of(parameters, check.latitude_deg)
    return cells.loss(sky.polyline_profile(check.vertices), check.table)


def sky_of(parameters, latitude):
    """The cells of a latitude: the ones prepared in the parameters, or calculated here."""
    return parameters.skies.get(latitude) or sky.Sky(latitude, parameters.declinations)


def run(parameters, site):
    cells = sky_of(parameters, site.latitude_deg)
    groups = module_groups(site, parameters.groups)
    heights = {h: height_result(parameters, site, cells, groups, h) for h in sorted(site.ray_tracing_pct)}
    return Study(groups, heights, parameters.table.total, validate(parameters))
