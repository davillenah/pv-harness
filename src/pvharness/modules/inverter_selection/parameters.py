"""Design parameters of the inverter selection. See docs/design-parameters.md."""
from dataclasses import dataclass

from pvharness.core.errors import ParameterError
from pvharness.core.parameters import ParameterReader

INVERTER_NUMBERS = ("pac_nom_kw", "pac_max_kw", "pdc_max_kw", "vdc_max_v", "mppt_min_v", "mppt_max_v",
                    "vfull_min_v", "mppt_count", "strings_per_mppt", "mppt_used", "mppt_current_a", "mppt_isc_a",
                    "iac_nom_a", "iac_max_a", "battery_inputs", "battery_min_v", "battery_max_v", "battery_charge_a",
                    "battery_discharge_a", "efficiency_max_pct", "efficiency_euro_pct", "temperature_min_c",
                    "temperature_max_c", "derating_from_c", "weight_kg")


@dataclass(frozen=True)
class Inverter:
    id: str
    brand: str
    model: str
    protection: str
    data: dict

    def value(self, name):
        return self.data[name]


@dataclass(frozen=True)
class Configuration:
    id: str
    inverter: Inverter
    units: int
    removed_modules: int


@dataclass(frozen=True)
class Losses:
    dc_factor: float
    cell_rise_k: float
    irradiance_boost: float


@dataclass(frozen=True)
class Load:
    name: str
    short_name: str
    power_kw: float
    # conversion efficiency and power factor at the supply; None when the declared power is the supply power
    efficiency: object = None
    power_factor: object = None
    voltage_range_v: object = None  # (lowest, highest) supply voltage the load accepts


@dataclass(frozen=True)
class Parameters:
    country: str
    grid: dict
    load: Load
    losses: Losses
    max_dc_ac: float
    specification: dict
    inverters: tuple
    configurations: tuple
    text: dict
    min_dc_ac: float = None


def _inverter(reader):
    data = {name: reader.number(name, -60) for name in INVERTER_NUMBERS}
    if data["mppt_used"] > data["mppt_count"]:
        raise ParameterError(f"inverter {reader.text('id')}: mppt_used exceeds mppt_count")
    if reader.raw("phases", None) is not None:
        data["phases"] = reader.integer("phases", 1)
    return Inverter(reader.text("id"), reader.text("brand"), reader.text("model"), reader.text("protection"), data)


def _configuration(reader, catalogue):
    key = reader.text("inverter")
    if key not in catalogue:
        raise ParameterError(f"configuration {reader.text('id')}: unknown inverter {key}")
    return Configuration(reader.text("id"), catalogue[key], reader.integer("units", 1),
                         reader.integer("removed_modules", 0))


def _load(reader):
    optional = {name: reader.number(name, 0.5, 1) for name in ("efficiency", "power_factor")
                if reader.raw(name, None) is not None}
    if reader.raw("voltage_range_v", None) is not None:
        low, high = reader.series("voltage_range_v", 2)
        if not 0 < low < high:
            raise ParameterError("inverter-selection.load.voltage_range_v: give the lowest and then the highest")
        optional["voltage_range_v"] = (low, high)
    return Load(reader.text("name"), reader.text("short_name"), reader.number("power_kw", 0.1), **optional)


def parse(raw):
    root = ParameterReader(raw, "inverter-selection")
    inverters = tuple(_inverter(item) for item in root.items("inverters"))
    catalogue = {i.id: i for i in inverters}
    configurations = tuple(_configuration(item, catalogue) for item in root.items("configurations"))
    load, losses = root.section("load"), root.section("losses")
    max_ratio = root.number("max_dc_ac", 1, 2)
    min_ratio = root.number("min_dc_ac", 0.3, max_ratio, None) if root.raw("min_dc_ac", None) is not None else None
    return Parameters(
        root.text("country"), root.section("grid").data,
        _load(load),
        Losses(losses.number("dc_factor", 0.5, 1), losses.number("cell_rise_k", 0, 20),
               losses.number("irradiance_boost", 1, 1.5)),
        max_ratio, root.section("specification").data, inverters, configurations,
        root.section("output_text").data, min_ratio)
