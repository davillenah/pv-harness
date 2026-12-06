"""Design parameters of the module selection. See docs/design-parameters.md."""
from dataclasses import dataclass

from pvharness.core.errors import ParameterError
from pvharness.core.parameters import ParameterReader
from pvharness.shared.allowance import Allowance
from pvharness.shared import row_spacing, thermal
from pvharness.shared.geometry import Geometry

CHECKS = ("availability", "iec61215", "iec61730", "datasheet")
CHECK_STATES = ("yes", "declared", "pending", "no")
THERMAL_MODELS = ("nmot", "sapm")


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


@dataclass(frozen=True)
class Candidate:
    id: str
    brand: str
    model: str
    technology: str
    pmax_w: float
    length_m: float
    width_m: float
    thickness_m: float
    weight_kg: float
    efficiency_pct: float
    voc_v: float
    vmp_v: float
    isc_a: float
    g_pmax_pct: float
    g_voc_pct: float
    nmot_c: float
    max_voltage_v: float
    test_load_pa: object
    rear_test_load_pa: object
    front_test_load_pa: object
    checks: dict
    source: str
    urls: tuple
    imp_a: object = None
    g_isc_pct: object = None
    series_fuse_a: object = None
    cells: str = ""
    iec61730_class: str = ""  # application class of the safety qualification
    bypass_diodes: object = None
    degradation_first_year_pct: object = None
    degradation_annual_pct: object = None
    product_warranty_years: object = None
    performance_warranty_years: object = None


@dataclass(frozen=True)
class Parameters:
    geometry: Geometry
    conditions: Conditions
    market: str
    candidates: tuple
    score_matrix: dict
    text: dict


def _allowance(reader):
    return Allowance(reader.number("end_clearance_min_m", 0, 20), reader.number("rail_segment_max_m", 1, 100),
                     reader.number("expansion_break_gap_m", 0, 1), reader.integer("walkway_count", 0),
                     reader.number("walkway_width_m", 0, 5))


def _geometry(reader):
    return Geometry(reader.number("available_length_m", 0.1), reader.number("available_width_m", 0.1),
                    reader.number("module_gap_m", 0, 1), reader.number("max_overhang_per_side_m", 0, 5),
                    reader.integer("max_rows", 1), reader.integer("modules_removed_for_structure", 0),
                    reader.text("mounting_type"), _allowance(reader.section("structure_allowance")),
                    row_spacing.parse(reader.section("row_spacing")) if reader.raw("row_spacing", None) else None)


def _conditions(reader):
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


def _candidate(reader):
    def optional(key, minimum=None, maximum=None):
        return None if reader.raw(key, None) is None else reader.number(key, minimum, maximum)

    checks = reader.section("checks")
    for name in CHECKS:
        if checks.text(name) not in CHECK_STATES:
            raise ParameterError(f"candidate checks.{name}: must be one of {CHECK_STATES}")
    return Candidate(
        reader.text("id"), reader.text("brand"), reader.text("model"), reader.text("technology"),
        reader.number("pmax_w", 1), reader.number("length_m", 0.1, 5), reader.number("width_m", 0.1, 5),
        reader.number("thickness_m", 0.001, 0.2), reader.number("weight_kg", 1), optional("efficiency_pct"),
        optional("voc_v", 0.01), optional("vmp_v", 0.01), optional("isc_a", 0.01), optional("g_pmax_pct"),
        optional("g_voc_pct"),
        optional("nmot_c"), reader.number("max_voltage_v", 1), reader.raw("test_load_pa"),
        optional("rear_test_load_pa"), optional("front_test_load_pa"),
        {name: checks.text(name) for name in CHECKS}, reader.text("source"), tuple(reader.raw("urls", [])),
        optional("imp_a"), optional("g_isc_pct"), optional("series_fuse_a"), reader.text("cells", ""),
        reader.text("iec61730_class", ""), None if reader.raw("bypass_diodes", None) is None else reader.integer("bypass_diodes", 0),
        optional("degradation_first_year_pct", 0, 100), optional("degradation_annual_pct", 0, 100),
        optional("product_warranty_years", 0), optional("performance_warranty_years", 0))


def _check_matrix(matrix, count):
    weights = matrix.get("weights", [])
    if not weights or any(not isinstance(w, (int, float)) or w <= 0 for w in weights):
        raise ParameterError("module-selection.score_matrix.weights: positive numbers are needed")
    for key, scores in matrix.get("scores", {}).items():
        if len(scores) != len(weights):
            raise ParameterError(f"module-selection.score_matrix.scores.{key}: one score per weight is needed")


def parse(raw):
    root = ParameterReader(raw, "module-selection")
    candidates = tuple(_candidate(item) for item in root.items("candidates"))
    if not candidates:
        raise ParameterError("module-selection.candidates: at least one candidate is needed")
    matrix = root.section("score_matrix").data
    _check_matrix(matrix, len(candidates))
    if len({c.id for c in candidates}) != len(candidates):
        raise ParameterError("module-selection.candidates: duplicated id")
    return Parameters(_geometry(root.section("geometry")), _conditions(root.section("conditions")),
                      root.text("market"), candidates, matrix,
                      root.section("output_text").data)
