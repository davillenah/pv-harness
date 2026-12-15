"""Design parameters of the inverter selection. See docs/design-parameters.md."""
from dataclasses import dataclass

from pvharness.core.errors import ParameterError
from pvharness.core.parameters import ParameterReader

DEFAULT_SENSITIVITY_RATIOS = (1.10, 1.15, 1.20, 1.25, 1.30)  # DC/AC ratios of the sensitivity table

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
    anti_islanding: object = None  # test reference of the anti-islanding protection, from the data sheet
    dc_rcd_type: object = None  # type of residual current device on the DC side, from the data sheet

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
    irradiance_boost_source: str


@dataclass(frozen=True)
class Parameters:
    losses: Losses
    max_dc_ac: float
    max_dc_ac_source: str
    specification: dict
    inverters: tuple
    configurations: tuple
    text: dict
    min_dc_ac: float = None
    sensitivity_ratios: tuple = DEFAULT_SENSITIVITY_RATIOS
    country: object = None  # the site data of the design basis, set when the study runs
    grid: object = None
    load: object = None


MAX_REFERENCE = 120


def _declared(reader, key):
    """An optional reference copied from the data sheet: a short text without the markers of a template."""
    if reader.raw(key, None) is None:
        return None
    value = reader.text(key).strip()
    if not value or len(value) > MAX_REFERENCE or "@@" in value:
        raise ParameterError(f"inverter {reader.text('id')}: {key} must be a text of 1 to {MAX_REFERENCE} characters")
    return value


def _inverter(reader):
    data = {name: reader.number(name, -60) for name in INVERTER_NUMBERS}
    if data["mppt_used"] > data["mppt_count"]:
        raise ParameterError(f"inverter {reader.text('id')}: mppt_used exceeds mppt_count")
    if reader.raw("phases", None) is not None:
        data["phases"] = reader.integer("phases", 1)
    # strings the design connects to each MPPT: a choice, at most the inputs of the data sheet (CHG-251)
    data["strings_per_mppt_used"] = (reader.integer("strings_per_mppt_used", 1, int(data["strings_per_mppt"]))
                                     if reader.raw("strings_per_mppt_used", None) is not None else data["strings_per_mppt"])
    return Inverter(reader.text("id"), reader.text("brand"), reader.text("model"), reader.text("protection"), data,
                    _declared(reader, "anti_islanding_reference"), _declared(reader, "dc_rcd_type"))


def _configuration(reader, catalogue):
    key = reader.text("inverter")
    if key not in catalogue:
        raise ParameterError(f"configuration {reader.text('id')}: unknown inverter {key}")
    return Configuration(reader.text("id"), catalogue[key], reader.integer("units", 1),
                         reader.integer("removed_modules", 0))


def _sensitivity(root):
    """Optional list of DC/AC ratios for the sensitivity table: increasing, each between 0.5 and 2."""
    if root.raw("sensitivity_ratios", None) is None:
        return DEFAULT_SENSITIVITY_RATIOS
    ratios = root.series("sensitivity_ratios")
    if any(not 0.5 <= r <= 2 for r in ratios) or list(ratios) != sorted(set(ratios)):
        raise ParameterError("electrical-design.inverter.sensitivity_ratios: increasing ratios between 0.5 and 2 expected")
    return tuple(float(r) for r in ratios)


def parse(raw):
    root = ParameterReader(raw, "electrical-design.inverter")
    inverters = tuple(_inverter(item) for item in root.items("inverters"))
    catalogue = {i.id: i for i in inverters}
    configurations = tuple(_configuration(item, catalogue) for item in root.items("configurations"))
    losses = root.section("losses")
    max_ratio = root.number("max_dc_ac", 1, 2)
    min_ratio = root.number("min_dc_ac", 0.3, max_ratio, None) if root.raw("min_dc_ac", None) is not None else None
    return Parameters(
        Losses(losses.number("dc_factor", 0.5, 1), losses.number("cell_rise_k", 0, 20),
               losses.number("irradiance_boost", 1, 1.5), losses.text("irradiance_boost_source")),
        max_ratio, root.text("max_dc_ac_source"), root.section("specification").data, inverters, configurations,
        root.section("output_text").data, min_ratio, _sensitivity(root))
