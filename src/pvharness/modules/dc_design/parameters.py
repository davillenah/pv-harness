"""Design parameters of the DC design. See docs/design-parameters.md."""
from dataclasses import dataclass

from pvharness.core.errors import ParameterError
from pvharness.core.parameters import ParameterReader
from pvharness.shared import inverter_position


@dataclass(frozen=True)
class Cable:
    extra_length_m: float
    max_drop_pct: float
    resistivity: float
    conductor_temperature_c: float
    ambient_under_modules_c: float
    sections_mm2: tuple
    minimum_section_mm2: float
    ampacity_30c_a: float
    temperature_factor: float
    bonding_section_mm2: float


@dataclass(frozen=True)
class Parameters:
    cable: Cable
    text: dict
    position: object = None  # legacy own value; the layout (`layout.inverter_position`) owns it


def parse(raw):
    root = ParameterReader(raw, "dc-design")
    cable = root.section("cable")
    sections = tuple(sorted(cable.series("sections_mm2")))
    minimum = cable.number("minimum_section_mm2", 1)
    if minimum not in sections:
        raise ParameterError("dc-design.cable.minimum_section_mm2: must be one of sections_mm2")
    return Parameters(
        Cable(cable.number("extra_length_m", 0), cable.number("max_drop_pct", 0.1, 10),
              cable.number("resistivity_ohm_mm2_m", 0.01, 0.05), cable.number("conductor_temperature_c", 0, 120),
              cable.number("ambient_under_modules_c", 0, 100), sections, minimum,
              cable.number("ampacity_30c_a", 1), cable.number("temperature_factor", 0.1, 1),
              cable.number("bonding_section_mm2", 1)),
        root.section("output_text").data,
        inverter_position.parse(root.raw("inverter_position", None), "dc-design.inverter_position"))
