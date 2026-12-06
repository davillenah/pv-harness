"""Design parameters of the AC design. See docs/design-parameters.md."""
from dataclasses import dataclass

from pvharness.core.parameters import ParameterReader
from pvharness.modules.ac_design.earthing import family


@dataclass(frozen=True)
class Cable:
    section_mm2: float
    resistance_ohm_km: float
    ampacity_a: float


@dataclass(frozen=True)
class Feeder:
    length_m: float
    conductor: str
    resistance_temperature_c: float
    max_drop_pct: float
    cables: tuple


@dataclass(frozen=True)
class Protection:
    breaker_ratings_a: tuple
    breaker_margin: float
    curve: str
    rcd_ma: float
    touch_voltage_v: float
    short_circuit_ka: float
    inverter_fault_factor: float


@dataclass(frozen=True)
class Metering:
    ct_primaries_a: tuple
    ct_secondary_a: float
    ct_margin: float


@dataclass(frozen=True)
class Transformer:
    rated_kva: float
    impedance_pct: float


@dataclass(frozen=True)
class SupplyCable:
    """From the transformers to the connection point."""
    length_m: float
    resistance_ohm_km: float
    reactance_ohm_km: float


@dataclass(frozen=True)
class Parameters:
    feeder: Feeder
    protection: Protection
    metering: Metering
    earthing_system: str
    nominal_voltage_v: float
    text: dict
    supply_transformers: tuple = ()  # transformers feeding the connection point, when known
    supply_cable: object = None  # SupplyCable; None: the bound is taken at the transformer terminals
    fault_voltage_factor: object = None  # of the standard in use; without it the estimate is no bound
    impedance_tolerance_pct: object = None
    required_earth_ohm: object = None  # a stricter requirement of the owner or the specification


def _cable(reader):
    return Cable(reader.number("section_mm2", 1), reader.number("resistance_ohm_km", 0.01),
                 reader.number("ampacity_a", 1))


def _transformers(root):
    if root.raw("supply_transformers", None) is None:
        return ()
    return tuple(Transformer(item.number("rated_kva", 1), item.number("impedance_pct", 1, 25))
                 for item in root.items("supply_transformers"))


def _supply_cable(root):
    if root.raw("supply_cable", None) is None:
        return None
    reader = root.section("supply_cable")
    return SupplyCable(reader.number("length_m", 0), reader.number("resistance_ohm_km", 0),
                       reader.number("reactance_ohm_km", 0))


def _optional(root, key, low, high):
    return None if root.raw(key, None) is None else root.number(key, low, high)


def parse(raw):
    root = ParameterReader(raw, "ac-design")
    family(root.text("earthing_system"))  # refuse an arrangement without wording before calculating
    feeder, protection, metering = root.section("feeder"), root.section("protection"), root.section("metering")
    cables = tuple(sorted((_cable(item) for item in feeder.items("cables")), key=lambda c: c.section_mm2))
    return Parameters(
        Feeder(feeder.number("length_m", 0.1), feeder.text("conductor"), feeder.number("resistance_temperature_c", 0),
               feeder.number("max_drop_pct", 0.1, 10), cables),
        Protection(tuple(sorted(protection.series("breaker_ratings_a"))), protection.number("breaker_margin", 1, 2),
                   protection.text("curve"), protection.number("rcd_ma", 1), protection.number("touch_voltage_v", 1),
                   protection.number("short_circuit_ka", 0.1), protection.number("inverter_fault_factor", 1, 5)),
        Metering(tuple(sorted(metering.series("ct_primaries_a"))), metering.number("ct_secondary_a", 1),
                 metering.number("ct_margin", 1, 3)),
        root.text("earthing_system"), root.number("nominal_voltage_v", 100), 
        root.section("output_text").data, _transformers(root), _supply_cable(root),
        _optional(root, "fault_voltage_factor", 1, 1.2), _optional(root, "transformer_impedance_tolerance_pct", 0, 20),
        _optional(root, "required_earth_resistance_ohm", 0.1, 10000))
