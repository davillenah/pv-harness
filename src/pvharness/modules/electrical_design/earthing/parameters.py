"""Design parameters of the earthing and protection. See docs/design-parameters.md."""
from dataclasses import dataclass

from pvharness.core.parameters import ParameterReader
from pvharness.modules.electrical_design.earthing.families import family


@dataclass(frozen=True)
class Parameters:
    earthing_system: str
    rcd_ma: float
    touch_voltage_v: float
    required_earth_ohm: object = None  # a stricter requirement of the owner or the specification


def parse(raw):
    root = ParameterReader(raw, "electrical-design.earthing")
    family(root.text("earthing_system"))  # refuse an arrangement without wording before calculating
    required = None if root.raw("required_earth_resistance_ohm", None) is None \
        else root.number("required_earth_resistance_ohm", 0.1, 10000)
    return Parameters(root.text("earthing_system"), root.number("rcd_ma", 1), root.number("touch_voltage_v", 1), required)
