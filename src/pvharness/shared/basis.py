"""Design basis shared by the studies: the structure available and the conditions the design must meet.

These are data of the project, not results of a study: the design-basis module validates and publishes them, and a
study that needs them rebuilds the typed objects from the published values.
"""
from dataclasses import dataclass

from pvharness.core.errors import ParameterError
from pvharness.shared import row_spacing, thermal
from pvharness.shared.allowance import Allowance
from pvharness.shared.geometry import Geometry

THERMAL_MODELS = ("nmot", "sapm")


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
class Conditions:
    ambient_max_c: float
    ambient_min_c: float
    irradiance_w_m2: float
    current_factor: float
    cold_cell_c: float
    peak_irradiance_w_m2: float
    system_voltage_v: int
    alternative_voltage_v: int
    load_safety_factor: float
    voc_irradiance_margin_pct: float = 0.0  # extra Voc for irradiance above 1000 W/m2 at low temperature
    inverter_vdc_max_v: object = None  # lowest maximum DC input voltage of the equipment, when known
    design_load_front_pa: object = None  # design loads of the site, from the load study of the project
    design_load_rear_pa: object = None
    mounting_temperature_rise_c: float = 0.0  # extra cell temperature of a mounting that breathes badly
    nmot_ambient_c: float = 20.0  # reference conditions of the NMOT test
    nmot_irradiance_w_m2: float = 800.0
    stc_cell_c: float = 25.0
    thermal_model: str = "nmot"  # nmot: NMOT of the datasheet; sapm: heat-loss set of the mounting
    thermal_set: str = ""
    wind_speed_m_s: float = 1.0  # design wind speed at the modules: low wind is the hot case
    thermal_coefficients: object = None  # own SAPM coefficients (a, b, dt_c, source) replacing a named set
    thermal: object = None  # the coefficients in force, once the set is known


def allowance(reader):
    return Allowance(reader.number("end_clearance_min_m", 0, 20), reader.number("rail_segment_max_m", 1, 100),
                     reader.number("expansion_break_gap_m", 0, 1), reader.integer("walkway_count", 0),
                     reader.number("walkway_width_m", 0, 5))


def geometry(reader):
    return Geometry(reader.number("available_length_m", 0.1), reader.number("available_width_m", 0.1),
                    reader.number("module_gap_m", 0, 1), reader.number("max_overhang_per_side_m", 0, 5),
                    reader.integer("max_rows", 1), reader.integer("modules_removed_for_structure", 0),
                    reader.text("mounting_type"), allowance(reader.section("structure_allowance")),
                    row_spacing.parse(reader.section("row_spacing")) if reader.raw("row_spacing", None) else None)


def conditions(reader):
    ambient_max = reader.number("ambient_max_c", -20, 70)
    ambient_min = reader.number("ambient_min_c", -60, 30)
    if ambient_min >= ambient_max:
        raise ParameterError("conditions: ambient_min_c must be below ambient_max_c")
    def optional(key, minimum):
        return None if reader.raw(key, None) is None else reader.number(key, minimum)

    model = reader.text("thermal_model", "nmot")
    if model not in THERMAL_MODELS:
        raise ParameterError(f"conditions.thermal_model: must be one of {THERMAL_MODELS}")
    named, own = reader.text("thermal_set", ""), reader.raw("thermal_coefficients", None)
    resolved = thermal.coefficients(named, own) if model == "sapm" and (named or own) else None
    return Conditions(ambient_max, ambient_min, reader.number("irradiance_w_m2", 100, 1500),
                      reader.number("current_factor", 1, 2), reader.number("cold_cell_temperature_c", -40, 40),
                      reader.number("peak_irradiance_w_m2", 500, 1500), reader.integer("system_voltage_v", 100),
                      reader.integer("alternative_voltage_v", 100), reader.number("load_safety_factor", 1, 5),
                      reader.number("voc_irradiance_margin_pct", 0, 10, default=0.0),
                      optional("inverter_vdc_max_v", 1), optional("design_load_front_pa", 0),
                      optional("design_load_rear_pa", 0),
                      reader.number("mounting_temperature_rise_c", 0, 40, default=0.0),
                      reader.number("nmot_ambient_c", 0, 40, default=20.0),
                      reader.number("nmot_irradiance_w_m2", 400, 1000, default=800.0),
                      reader.number("stc_cell_c", 0, 40, default=25.0), model, named,
                      reader.number("wind_speed_m_s", 0, 30, default=1.0), own, resolved)


def geometry_from(data):
    """The structure from the published values (see ``geometry`` for what each field is)."""
    data = dict(data)
    spacing = data.pop("spacing", None)
    return Geometry(allowance=Allowance(**data.pop("allowance")),
                    spacing=row_spacing.Spacing(**spacing) if spacing else None, **data)


def conditions_from(data):
    """The design conditions from the published values."""
    data = dict(data)
    coefficients = data.get("thermal")
    return Conditions(**{**data, "thermal": thermal.Coefficients(**coefficients) if coefficients else None})


def load(reader):
    optional = {name: reader.number(name, 0.5, 1) for name in ("efficiency", "power_factor")
                if reader.raw(name, None) is not None}
    if reader.raw("voltage_range_v", None) is not None:
        low, high = reader.series("voltage_range_v", 2)
        if not 0 < low < high:
            raise ParameterError("design-basis.load.voltage_range_v: give the lowest and then the highest")
        optional["voltage_range_v"] = (low, high)
    return Load(reader.text("name"), reader.text("short_name"), reader.number("power_kw", 0.1), **optional)


def load_profile(load):
    """The load as the studies receive it: what the project declared and nothing else."""
    profile = dict(name=load.name, short_name=load.short_name, power_kw=load.power_kw)
    declared = dict(efficiency=load.efficiency, power_factor=load.power_factor,
                    voltage_range_v=list(load.voltage_range_v) if load.voltage_range_v else None)
    return {**profile, **{name: value for name, value in declared.items() if value is not None}}


def load_from(profile):
    """The typed load from its published profile."""
    data = dict(profile)
    if data.get("voltage_range_v"):
        data["voltage_range_v"] = tuple(data["voltage_range_v"])
    return Load(**data)
