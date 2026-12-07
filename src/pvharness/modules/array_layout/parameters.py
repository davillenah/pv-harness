"""Design parameters of the array layout. Structure and module data come from earlier modules."""
from dataclasses import dataclass

from pvharness.core.parameters import ParameterReader
from pvharness.shared import implantation, inverter_position


@dataclass(frozen=True)
class PvModule:
    length_m: float
    width_m: float
    pmax_w: float


@dataclass(frozen=True)
class Parameters:
    reference_module: PvModule
    text: dict
    areas: tuple = ()  # empty: the single reference structure
    inverter_position: object = None  # InverterPosition in the layout frame; None: not declared


def parse(raw):
    root = ParameterReader(raw, "array-layout")
    reference = root.section("reference_module")
    module = PvModule(reference.number("length_m", 0.1, 5), reference.number("width_m", 0.1, 5),
                      reference.number("power_w", 1))
    areas = implantation.parse(root.section("implantation")) if root.raw("implantation", None) else ()
    if any(a.tilt_deg is not None or a.azimuth_deg is not None for a in areas):
        root.section("output_text").section("areas").text("other_planes")  # wording of the open matter
    return Parameters(module, root.section("output_text").data, areas,
                      inverter_position.parse(root.raw("inverter_position", None), "array-layout.inverter_position"))
