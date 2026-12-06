"""Rotation of a single-axis tracker, its surface normal and the shade between its rows. Pure, array-friendly.

Equations follow the pvlib implementation (R-016, R-017 in knowledge/research.json): Marion and Dobos for the ideal
rotation of an axis with any tilt, Anderson and Mikofski for backtracking with a cross-axis slope, Anderson and
Jensen (Eq. 12) for the shaded fraction. The axis azimuth is from north, the axis tilt is positive downward toward
that azimuth, and a positive rotation is right-handed about the axis (with an axis azimuth of 180 degrees and no
tilt it faces west).
"""
import numpy as np


def ideal_rotation(east, north, up, axis_azimuth_deg, axis_tilt_deg=0.0):
    """Rotation that points the surface at the sun; east, north and up are the components of the sun direction."""
    azimuth, tilt = np.radians(axis_azimuth_deg), np.radians(axis_tilt_deg)
    across = east * np.cos(azimuth) - north * np.sin(azimuth)
    along = (east * np.sin(azimuth) * np.sin(tilt) + north * np.sin(tilt) * np.cos(azimuth) + up * np.cos(tilt))
    return np.degrees(np.arctan2(across, along))


def backtrack(ideal_deg, gcr, cross_slope_deg=0.0):
    """Rotation and a flag that tells where it was moved so that a row does not shade the next one."""
    ideal = np.asarray(ideal_deg, dtype=float)
    slope = np.radians(cross_slope_deg)
    ratio = np.abs(np.cos(np.radians(ideal) - slope) / (gcr * np.cos(slope)))
    moved = ratio < 1
    correction = np.degrees(np.arccos(np.minimum(ratio, 1.0)))
    return np.where(moved, ideal - np.sign(ideal) * correction, ideal), moved


def normal(theta_deg, axis_azimuth_deg, axis_tilt_deg=0.0):
    """East, north and up components of the unit normal of the surface."""
    theta = np.radians(theta_deg)
    a, t = np.radians(-axis_azimuth_deg), np.radians(-axis_tilt_deg)
    east = np.sin(a) * np.sin(t) * np.cos(theta) + np.cos(a) * np.sin(theta)
    north = np.sin(a) * np.sin(theta) - np.cos(a) * np.sin(t) * np.cos(theta)
    up = np.cos(t) * np.cos(theta)
    return east, north, up


def surface_tilt(theta_deg, axis_tilt_deg=0.0):
    return np.degrees(np.arccos(np.cos(np.radians(theta_deg)) * np.cos(np.radians(axis_tilt_deg))))


def shaded_fraction(ideal_deg, theta_deg, gcr, cross_slope_deg=0.0):
    """Share of a row in the shade of the previous one, both with the same rotation and the axis at the surface."""
    psi, theta, slope = (np.radians(v) for v in (ideal_deg, theta_deg, cross_slope_deg))
    lit = np.abs(np.cos(theta - psi)) * np.cos(slope)
    visible = np.cos(psi - slope) / (gcr * np.maximum(lit, 1e-12))
    return np.clip(1 - visible, 0.0, 1.0)


def rotation(east, north, up, axis_azimuth_deg, axis_tilt_deg, max_rotation_deg, gcr, backtracking, slope_deg=0.0):
    """Ideal, applied (backtracked when asked, then limited) and flag of backtracking, and the rotation before the limit."""
    ideal = ideal_rotation(east, north, up, axis_azimuth_deg, axis_tilt_deg)
    angle, moved = backtrack(ideal, gcr, slope_deg) if backtracking else (ideal, np.zeros_like(ideal, dtype=bool))
    return ideal, np.clip(angle, -max_rotation_deg, max_rotation_deg), moved, angle


def orientation_of(axis_azimuth_deg, axis_tilt_deg, max_rotation_deg, gcr, backtracking, slope_deg=0.0):
    """The ``orient`` function of ``hourly.mean_day``: surface normal of the tracker at every sun direction."""
    def orient(east, north, up):
        _, applied, _, _ = rotation(east, north, up, axis_azimuth_deg, axis_tilt_deg, max_rotation_deg, gcr,
                                 backtracking, slope_deg)
        return normal(applied, axis_azimuth_deg, axis_tilt_deg)

    return orient


def orientation_from(tracking):
    """``orientation_of`` for the record a tracker study publishes (axis_azimuth_deg, axis_tilt_deg, ...)."""
    return orientation_of(tracking["axis_azimuth_deg"], tracking["axis_tilt_deg"], tracking["max_rotation_deg"],
                          tracking["gcr"], tracking["backtracking"], tracking["cross_slope_deg"])
