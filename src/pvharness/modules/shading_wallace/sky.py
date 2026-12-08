"""The sky divided in sun-path cells, and the share of each cell hidden by an obstacle profile. Pure geometry.

Angles are in degrees; azimuth is measured from the equator-facing North, positive towards East.
"""
import numpy as np

from pvharness.modules.shading_wallace.parameters import BANDS, COLUMNS
from pvharness.shared import solar_geometry

AZIMUTHS = np.arange(-150, 150, 0.25)
ELEVATIONS = np.arange(0, 90, 0.25)
HOUR_ANGLE_STEP = 15
CELL_EDGE_POINTS = 12
QUARTERS = 4


def sun_position(latitude, declination, hour_angles):
    """Azimuth and elevation of the sun. Positive hour angles are in the afternoon."""
    east, north, cos_zenith = solar_geometry.sun_components(latitude, declination, np.asarray(hour_angles))
    return np.degrees(np.arctan2(east, north)), np.degrees(np.arcsin(np.clip(cos_zenith, -1, 1)))


def cell_outline(latitude, declinations, band, column):
    """Polygon of one cell. Odd columns lie West of solar noon, even columns East."""
    first, last = declinations[band], declinations[band + 1]
    index = (column - 1) // 2
    if column % 2:
        start, end = HOUR_ANGLE_STEP * index, HOUR_ANGLE_STEP * (index + 1)
    else:
        start, end = -HOUR_ANGLE_STEP * (index + 1), -HOUR_ANGLE_STEP * index
    deltas = np.linspace(first, last, CELL_EDGE_POINTS)
    hours = np.linspace(start, end, CELL_EDGE_POINTS)
    edges = [(d, start) for d in deltas] + [(last, h) for h in hours]
    edges += [(d, end) for d in deltas[::-1]] + [(first, h) for h in hours[::-1]]
    points = [sun_position(latitude, d, h) for d, h in edges]
    return np.array([(float(a), max(float(e), 0.0)) for a, e in points])


def inside(polygon, x, y):
    """Even-odd rule for many points at once."""
    result = np.zeros(x.shape, dtype=bool)
    previous = polygon[-1]
    for current in polygon:
        (x1, y1), (x2, y2) = previous, current
        if y1 != y2:
            crosses = (y1 > y) != (y2 > y)
            result ^= crosses & (x < x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        previous = current
    return result


class Sky:
    """Cells of one latitude, sampled once and reused for every obstacle profile."""

    def __init__(self, latitude, declinations):
        grid_az, grid_el = np.meshgrid(AZIMUTHS, ELEVATIONS)
        az, el = grid_az.ravel(), grid_el.ravel()
        self.outlines, self.samples = {}, {}
        for band in range(BANDS):
            for column in range(1, COLUMNS + 1):
                outline = cell_outline(latitude, declinations, band, column)
                low, high = outline.min(axis=0), outline.max(axis=0)
                near = (az >= low[0]) & (az <= high[0]) & (el >= low[1]) & (el <= high[1])
                points_az, points_el = az[near], el[near]
                within = inside(outline, points_az, points_el)
                self.outlines[band, column] = outline
                self.samples[band, column] = (points_az[within], points_el[within])

    def to_arrays(self):
        """The cells as plain arrays, to be stored."""
        arrays = {}
        for (band, column), outline in self.outlines.items():
            arrays[f"outline-{band}-{column}"] = outline
            arrays[f"az-{band}-{column}"], arrays[f"el-{band}-{column}"] = self.samples[band, column]
        return arrays

    @classmethod
    def from_arrays(cls, arrays):
        cells = cls.__new__(cls)
        cells.outlines, cells.samples = {}, {}
        for band in range(BANDS):
            for column in range(1, COLUMNS + 1):
                cells.outlines[band, column] = arrays[f"outline-{band}-{column}"]
                cells.samples[band, column] = (arrays[f"az-{band}-{column}"], arrays[f"el-{band}-{column}"])
        return cells

    def loss(self, profile_elevation, table):
        """Irradiation lost (percent) with the covered share of each cell rounded to quarters."""
        total = 0.0
        for (band, column), (az, el) in self.samples.items():
            if not az.size:
                continue
            covered = np.mean(el < np.interp(az, AZIMUTHS, profile_elevation))
            total += table.columns[column][band] * round(float(covered) * QUARTERS) / QUARTERS
        return total


def cylinder_profile(point, obstacles, height_m):
    """Elevation of the obstacle tops against azimuth, seen from ``point`` (east, north)."""
    radians = np.radians(AZIMUTHS)
    directions = np.stack([np.sin(radians), np.cos(radians)], axis=1)
    elevation = np.zeros_like(AZIMUTHS)
    for obstacle in obstacles:
        offset = np.array(point) - np.array([obstacle["x_m"], obstacle["y_m"]])
        b = 2 * directions @ offset
        discriminant = b * b - 4 * (offset @ offset - obstacle["radius_m"] ** 2)
        distance = (-b - np.sqrt(np.clip(discriminant, 0, None))) / 2
        seen = (discriminant >= 0) & (distance > 0)
        angle = np.degrees(np.arctan2(height_m, np.where(seen, distance, 1.0)))
        elevation = np.maximum(elevation, np.where(seen, angle, 0.0))
    return elevation


def polyline_profile(vertices):
    """Profile given as consecutive (azimuth, elevation) vertices."""
    elevation = np.zeros_like(AZIMUTHS)
    for (a1, e1), (a2, e2) in zip(vertices, vertices[1:]):
        low, high = sorted((a1, a2))
        if high - low < 1e-9:
            continue
        span = (AZIMUTHS >= low) & (AZIMUTHS <= high)
        elevation[span] = np.maximum(elevation[span], e1 + (e2 - e1) * (AZIMUTHS[span] - a1) / (a2 - a1))
    return elevation
