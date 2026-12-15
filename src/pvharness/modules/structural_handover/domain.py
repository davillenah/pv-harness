"""Closed data of the generator for the structural engineer. Pure: no files."""
import math
from dataclasses import dataclass


@dataclass(frozen=True)
class Generator:
    modules: int
    brand: str
    model: str
    power_w: float
    technology: str
    length_m: float
    width_m: float
    thickness_m: float
    weight_kg: float
    tilt_deg: float
    azimuth_deg: float
    portrait: bool
    rows: int | None
    pitch_m: float | None
    occupied_length_m: float | None
    inverters: int | None
    inverter_model: str | None
    inverter_weight_kg: float | None


@dataclass(frozen=True)
class Sheet:
    generator: Generator
    total_weight_kg: float
    slope_m: float
    rise_m: float
    projection_m: float
    inverter_total_kg: float | None


def run(generator):
    """Weights and the geometry of the inclined plane: the side of the module along the slope is its length
    when it stands upright (portrait) and its width when it lies (landscape)."""
    g = generator
    slope = g.length_m if g.portrait else g.width_m
    tilt = math.radians(g.tilt_deg)
    inverter_total = None if g.inverters is None or g.inverter_weight_kg is None else g.inverters * g.inverter_weight_kg
    return Sheet(g, g.modules * g.weight_kg, slope, slope * math.sin(tilt), slope * math.cos(tilt), inverter_total)
