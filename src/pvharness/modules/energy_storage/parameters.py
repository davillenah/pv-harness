"""Loads and equipment of the stored-energy system. See docs/project-setup.md."""
from dataclasses import dataclass

from pvharness.core.parameters import ParameterReader


@dataclass(frozen=True)
class Load:
    name: str
    quantity: int
    power_w: float
    hours_per_day: float
    simultaneity: float
    surge_factor: float
    essential: bool


@dataclass(frozen=True)
class Battery:
    depth_of_discharge: float
    charge_efficiency: float
    discharge_efficiency: float
    unit_capacity_kwh: float
    max_discharge_c: float
    autonomy_days: float
    backup_hours: float


@dataclass(frozen=True)
class Parameters:
    loads: tuple
    battery: Battery
    performance_ratio: float
    inverter_efficiency: float
    inverter_margin: float
    generator_kw: object  # None: there is no backup generator
    text: dict


def _load(reader):
    return Load(reader.text("name"), reader.integer("quantity", 1), reader.number("power_w", 0.1),
                reader.number("hours_per_day", 0, 24), reader.number("simultaneity", 0, 1),
                reader.number("surge_factor", 1, 15), bool(reader.raw("essential")))


def parse(raw):
    root = ParameterReader(raw, "energy-storage")
    battery, inverter = root.section("battery"), root.section("inverter")
    generator = None
    if root.raw("generator_kw", None) is not None:
        generator = root.number("generator_kw", 0.1)
    return Parameters(
        tuple(_load(item) for item in root.items("loads")),
        Battery(battery.number("depth_of_discharge", 0.05, 1), battery.number("charge_efficiency", 0.5, 1),
                battery.number("discharge_efficiency", 0.5, 1), battery.number("unit_capacity_kwh", 0.1),
                battery.number("max_discharge_c", 0.05, 10), battery.number("autonomy_days", 0, 30),
                battery.number("backup_hours", 0, 720)),
        root.number("performance_ratio", 0.3, 1), inverter.number("efficiency", 0.5, 1),
        inverter.number("power_margin", 1, 3), generator, root.section("output_text").data)
