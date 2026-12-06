"""Search of the plane of maximum annual irradiation: coarse grid, then local refinement."""
from dataclasses import dataclass

import numpy as np

from pvharness.modules.solar_resource.domain import MONTHS
from pvharness.modules.solar_resource.parameters import Plane

DEFAULT_TILT_STEP = 2.5
DEFAULT_AZIMUTH_STEP = 7.5
DEFAULT_REFINE_TILT_SPAN = 3
REFINE_AZIMUTH_STEPS = 7


@dataclass(frozen=True)
class Optimum:
    value: float
    tilt: float
    azimuth: float
    grid: object
    tilts: object
    azimuths: object


def search(model, ghi, albedo, limits, grid_points, refine_points):
    tilt_step = limits.get("tilt_step", DEFAULT_TILT_STEP)
    azimuth_step = limits.get("azimuth_step", DEFAULT_AZIMUTH_STEP)
    span = limits.get("refine_tilt_span", DEFAULT_REFINE_TILT_SPAN)
    tilts = np.arange(limits["tilt_min"], limits["tilt_max"] + 1, tilt_step)
    azimuths = np.arange(limits["azimuth_min"], limits["azimuth_max"], azimuth_step)
    months = [model.month_basics(m, ghi) for m in range(MONTHS)]
    grid = np.zeros((len(tilts), len(azimuths)))
    for i, tilt in enumerate(tilts):
        for j, azimuth in enumerate(azimuths):
            total = 0
            for m, basics in enumerate(months):
                total += model.irradiation(basics, Plane(tilt, azimuth, albedo), grid_points).total * model.days[m]
            grid[i, j] = total / sum(model.days)
    i, j = np.unravel_index(grid.argmax(), grid.shape)
    offsets = np.linspace(-azimuth_step, azimuth_step, REFINE_AZIMUTH_STEPS)
    low, high = max(limits["tilt_min"], tilts[i] - span), min(limits["tilt_max"], tilts[i] + span)
    best = (0, 0, 0)
    for tilt in np.arange(low, high + 0.1, 1.0):
        for offset in offsets:
            azimuth = float((azimuths[j] + offset) % 360)
            value = model.annual(ghi, Plane(float(tilt), azimuth, albedo), refine_points)
            if value > best[0]:
                best = (value, float(tilt), azimuth)
    return Optimum(best[0], best[1], best[2], grid, tilts, azimuths)
