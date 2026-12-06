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
class Parameters:
    losses: Losses
    max_dc_ac: float
    specification: dict
    inverters: tuple
    configurations: tuple
    text: dict
    min_dc_ac: float = None
    country: object = None  # the site data of the design basis, set when the study runs
    grid: object = None
    load: object = None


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


def parse(raw):
    root = ParameterReader(raw, "inverter-selection")
    inverters = tuple(_inverter(item) for item in root.items("inverters"))
    catalogue = {i.id: i for i in inverters}
    configurations = tuple(_configuration(item, catalogue) for item in root.items("configurations"))
    losses = root.section("losses")
    max_ratio = root.number("max_dc_ac", 1, 2)
    min_ratio = root.number("min_dc_ac", 0.3, max_ratio, None) if root.raw("min_dc_ac", None) is not None else None
    return Parameters(
        Losses(losses.number("dc_factor", 0.5, 1), losses.number("cell_rise_k", 0, 20),
               losses.number("irradiance_boost", 1, 1.5)),
        max_ratio, root.section("specification").data, inverters, configurations,
        root.section("output_text").data, min_ratio)
