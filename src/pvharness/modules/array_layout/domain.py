"""Comparison of layout options. Pure functions."""
import math
from dataclasses import dataclass

from pvharness.core.errors import SelectionError
from pvharness.shared.geometry import layout
from pvharness.shared.orientation import Landscape, ORIENTATIONS, Portrait

LANDSCAPE_OPTION, PORTRAIT_OPTION, REFERENCE_OPTION = "A", "B", "C"


@dataclass(frozen=True)
class Option:
    key: str
    module: object
    orientation: str
    layout: object
    pitch_m: float
    module_area_m2: float
    efficiency_pct: float


@dataclass(frozen=True)
class Study:
    options: dict
    adopted: str
    high_edge_rise_m: float

    @property
    def chosen(self):
        return self.options[self.adopted]


def _option(key, module, orientation, geometry, tilt_deg):
    result = layout(module, orientation, geometry, tilt_deg)
    area = module.length_m * module.width_m
    return Option(key, module, orientation.name, result, result.along_m + geometry.gap_m, result.count * area,
                  module.pmax_w / 1000 / area * 100)


def compare(module, reference, geometry, tilt_deg, configuration=None):
    """Options A and B use the selected module; C is a smaller reference module.

    The adopted option is the orientation that installs more power; ``configuration`` forces one.
    """
    options = {o.key: o for o in (
        _option(LANDSCAPE_OPTION, module, Landscape(), geometry, tilt_deg),
        _option(PORTRAIT_OPTION, module, Portrait(), geometry, tilt_deg),
        _option(REFERENCE_OPTION, reference, Portrait(), geometry, tilt_deg))}
    keys = {Landscape.name: LANDSCAPE_OPTION, Portrait.name: PORTRAIT_OPTION}
    if configuration is None:
        admissible = [o for o in ORIENTATIONS if options[keys[o.name]].layout.admissible]
        configuration = max(admissible, key=lambda o: options[keys[o.name]].layout.kwp).name if admissible else None
    adopted = keys.get(configuration)
    if adopted is None or not options[adopted].layout.admissible:
        raise SelectionError(f"configuration {configuration!r} is not admissible on this structure")
    across = Portrait().sides(module)[1] if adopted == PORTRAIT_OPTION else Landscape().sides(module)[1]
    return Study(options, adopted, across * math.sin(math.radians(tilt_deg)))
