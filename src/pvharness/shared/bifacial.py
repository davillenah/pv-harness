"""Rear irradiation of bifacial modules in fixed rows: a first estimate with view factors over the year.

The rear face sees the ground with the view factor (1 + cos b) / 2 and the sky behind it with (1 - cos b) / 2. Of
the ground it sees, the share shaded by the rows themselves is taken as the ground coverage ratio. The ground
reflects the global horizontal irradiation with the albedo; the sky gives its diffuse part. Shading of the rear face
by the structure and the mismatch it causes are declared losses. A detailed model (infinite sheds, ray tracing) gives
a better value and should confirm it before relying on it.
"""
import math


def ground_coverage(rows, row_pitch_m, projected_width_m, tilt_deg):
    """Collector width over row pitch, from the projected width of the field; 0 for a single row."""
    if not rows or rows < 2 or not row_pitch_m:
        return 0.0
    projected_row = projected_width_m - (rows - 1) * row_pitch_m
    width = projected_row / math.cos(math.radians(tilt_deg)) if tilt_deg < 89 else projected_row
    return min(1.0, max(0.0, width / row_pitch_m))


def rear_irradiation(ghi, diffuse, albedo, tilt_deg, coverage):
    """Irradiation on the rear face, in the units of ghi and diffuse."""
    cosine = math.cos(math.radians(tilt_deg))
    return albedo * ghi * (1 + cosine) / 2 * (1 - coverage) + diffuse * (1 - cosine) / 2


def gain_pct(rear, front, bifaciality_pct, rear_shading_pct, rear_mismatch_pct):
    """Energy gain of the rear face, in % of the front one."""
    return (bifaciality_pct * rear / front * (1 - rear_shading_pct / 100) * (1 - rear_mismatch_pct / 100))
