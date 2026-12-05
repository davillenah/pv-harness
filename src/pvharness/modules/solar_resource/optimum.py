"""Search of the plane of maximum annual irradiation: coarse grid, then local refinement."""
from dataclasses import dataclass

import numpy as np

from pvharness.modules.solar_resource.domain import DAYS_PER_YEAR, MONTHS
from pvharness.modules.solar_resource.parameters import Plane

TILT_STEP = 2.5
AZIMUTH_STEP = 7.5
REFINE_TILT_SPAN = 3
REFINE_AZIMUTH_OFFSETS = (-7.5, -5, -2.5, 0, 2.5, 5, 7.5)


@dataclass(frozen=True)
class Optimum:
    value: float
    tilt: float
    azimuth: float
    grid: object
    tilts: object
    azimuths: object


def search(model, ghi, albedo, limits, grid_points, refine_points):
    tilts = np.arange(limits["tilt_min"], limits["tilt_max"] + 1, TILT_STEP)
    azimuths = np.arange(limits["azimuth_min"], limits["azimuth_max"], AZIMUTH_STEP)
    months = [model.month_basics(m, ghi) for m in range(MONTHS)]
    grid = np.zeros((len(tilts), len(azimuths)))
    for i, tilt in enumerate(tilts):
        for j, azimuth in enumerate(azimuths):
            total = 0
            for m, basics in enumerate(months):
                total += model.irradiation(basics, Plane(tilt, azimuth, albedo), grid_points).total * model.days[m]
            grid[i, j] = total / DAYS_PER_YEAR
    i, _ = np.unravel_index(grid.argmax(), grid.shape)
    best = (0, 0, 0)
    for tilt in np.arange(max(0, tilts[i] - REFINE_TILT_SPAN), tilts[i] + REFINE_TILT_SPAN + 0.1, 1.0):
        for offset in REFINE_AZIMUTH_OFFSETS:
            value = model.annual(ghi, Plane(tilt, offset % 360, albedo), refine_points)
            if value > best[0]:
                best = (value, tilt, offset % 360)
    return Optimum(best[0], best[1], best[2], grid, tilts, azimuths)
