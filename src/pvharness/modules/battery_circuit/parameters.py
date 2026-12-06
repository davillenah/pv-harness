"""Design parameters of the battery circuit. See docs/design-parameters.md."""
from dataclasses import dataclass

from pvharness.core.parameters import ParameterReader


@dataclass(frozen=True)
class Cable:
    section_mm2: float
    ampacity_a: float


@dataclass(frozen=True)
class Parameters:
    nominal_voltage_v: float
    minimum_voltage_v: float
    inverter_efficiency: float
    controller_margin: float
    protection_margin: float
    ratings_a: tuple
    length_m: float
    resistivity_ohm_mm2_m: float
    max_drop_pct: float
    cables: tuple
    inverter_surge_kw: object = None  # starting power the inverter withstands


def parse(raw):
    root = ParameterReader(raw, "battery-circuit")
    bus, protection, cable = root.section("bus"), root.section("protection"), root.section("cable")
    nominal = bus.number("nominal_voltage_v", 12)
    cables = tuple(sorted((Cable(item.number("section_mm2", 1), item.number("ampacity_a", 1))
                           for item in cable.items("options")), key=lambda c: c.section_mm2))
    return Parameters(nominal, bus.number("minimum_voltage_v", 10, nominal), root.number("inverter_efficiency", 0.5, 1),
                      root.number("controller_margin", 1, 2), protection.number("margin", 1, 2),
                      tuple(sorted(protection.series("ratings_a"))), cable.number("length_m", 0.1),
                      cable.number("resistivity_ohm_mm2_m", 0.01, 0.05), cable.number("max_drop_pct", 0.1, 10), cables,
                      None if root.raw("inverter_surge_kw", None) is None else root.number("inverter_surge_kw", 0.1))
