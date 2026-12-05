"""Design parameters of the shading study."""
from dataclasses import dataclass

from pvharness.core.errors import ParameterError
from pvharness.core.parameters import ParameterReader


@dataclass(frozen=True)
class Obstacle:
    """Vertical cylinder; position measured from the start of the structure, x east and y north."""

    name: str
    x_m: float
    y_m: float
    radius_m: float


@dataclass(frozen=True)
class Parameters:
    obstacles: tuple
    heights_m: tuple
    estimated_heights_m: tuple
    design_height_m: float
    incidence_b0: float
    min_cos_zenith: float
    structure_height_m: float
    distance_heights_m: tuple
    low_sun_margin_deg: float
    winter_declination_deg: float
    groups: int
    text: dict


def parse(raw):
    root = ParameterReader(raw, "shading")
    obstacles = tuple(Obstacle(o.text("name"), o.number("x_m"), o.number("y_m"), o.number("radius_m", 0.1))
                      for o in root.items("obstacles"))
    heights = tuple(root.series("heights_m"))
    estimated = tuple(root.series("estimated_heights_m", 2))
    if not set(estimated) <= set(heights):
        raise ParameterError("shading.estimated_heights_m must be two of heights_m")
    design = root.number("design_height_m", 0)
    if design not in heights:
        raise ParameterError("shading.design_height_m must be one of heights_m")
    return Parameters(obstacles, heights, estimated, design, root.number("incidence_b0", 0, 0.5),
                      root.number("min_cos_zenith", 0.001, 0.5), root.number("structure_height_m", 0),
                      tuple(root.series("distance_heights_m")), root.number("low_sun_margin_deg", 0, 30),
                      root.number("winter_declination_deg", -24, 24), root.integer("groups", 1, 100),
                      root.section("output_text").data)
