"""Design parameters of the wind study."""
from dataclasses import dataclass

from pvharness.core.errors import ParameterError
from pvharness.core.parameters import ParameterReader

ZONES = ("G", "A", "B", "C")
LOCAL = ZONES[1:]
FLOWS = ("clear", "obstructed")


@dataclass(frozen=True)
class Climate:
    """Basic data of the wind pressure; pressures of the code are strength level."""

    speed_m_s: float
    risk_category: str
    directionality: float
    topography: float
    ground_altitude_m: float
    altitude_decay: float
    gust: float
    air_factor: float
    service_divisor: float


@dataclass(frozen=True)
class FigureLimits:
    """Validity of the free roof figures and who accepted their use outside it."""

    height_ratio: tuple
    acceptance: str
    global_flat_below_deg: float
    zone_width: tuple
    minimum_pressure_kpa: float


@dataclass(frozen=True)
class Exposure:
    adopted: str
    heights_m: tuple
    categories: dict


@dataclass(frozen=True)
class Fixing:
    friction_coefficient: float
    accessory_load_kpa: float
    friction_surfaces: int
    continuity_factor: float
    support_spans_modules: tuple
    rails_per_row: int
    safety_factor: float = None  # taken from the design basis (load_safety_factor), not from these inputs


@dataclass(frozen=True)
class Parameters:
    climate: Climate
    structure_height_m: float
    module_rise_m: float
    exposure: Exposure
    coefficients: dict
    global_cases: dict
    limits: FigureLimits
    fixing: Fixing
    max_structure_uplift_kn: object
    text: dict


def _values(entry, size, where):
    if not isinstance(entry, list) or len(entry) != size:
        raise ParameterError(f"wind-action.coefficients.{where}: {size} values expected")
    return tuple(float(v) for v in entry)


def _table(reader, name, row):
    table = {float(key): row(key, entry) for key, entry in reader.section(name).data.items()}
    if len(table) < 2:
        raise ParameterError(f"wind-action.coefficients.{name}: at least two tilt angles are required")
    return dict(sorted(table.items()))


def _local_row(key, entry):
    """Maximum, minimum with clear flow and minimum with obstructed flow of every local zone."""
    return {zone: _values(entry.get(zone), 3, f"local.{key}.{zone}") for zone in LOCAL}


def _global_row(key, entry):
    """Windward and leeward half coefficients of every load case; the name states the flow."""
    cases = {name: _values(pair, 2, f"global.{key}.{name}") for name, pair in entry.items()}
    for flow in FLOWS:
        if not any(flow in name for name in cases):
            raise ParameterError(f"wind-action.coefficients.global.{key}: no {flow} flow case")
    return cases


def _exposure(reader):
    categories = {k: tuple(v) for k, v in reader.section("categories").data.items()}
    heights = tuple(reader.series("heights_m", 2))
    adopted = reader.text("adopted")
    if adopted not in categories or heights[0] >= heights[1]:
        raise ParameterError("wind-action.exposure: unknown category or heights not increasing")
    return Exposure(adopted, heights, categories)


def _climate(reader):
    return Climate(reader.number("basic_speed_m_s", 1, 120), reader.text("risk_category"),
                   reader.number("directionality_factor", 0.1, 1.5), reader.number("topography_factor", 0.1, 5),
                   reader.number("ground_altitude_m", -500, 6000), reader.number("altitude_decay_per_m", 0, 0.001),
                   reader.number("gust_factor", 0.1, 2), reader.number("pressure_constant", 0.1, 1),
                   reader.number("service_divisor", 1, 2))


def _limits(reader):
    ratio = tuple(reader.series("height_ratio_range", 2))
    width = (reader.number("zone_width_dimension_fraction", 0, 1), reader.number("zone_width_height_fraction", 0, 1),
             reader.number("zone_width_least_fraction", 0, 1), reader.number("zone_width_least_m", 0, 5))
    return FigureLimits(ratio, str(reader.raw("range_acceptance", "")).strip(),
                        reader.number("global_flat_below_deg", 0, 45), width,
                        reader.number("minimum_pressure_kpa", 0, 5))


def parse(raw):
    root = ParameterReader(raw, "wind-action")
    f, s = root.section("fixing"), root.section("site")
    fixing = Fixing(f.number("friction_coefficient", 0, 1), f.number("accessory_load_kpa", 0, 2),
                    f.integer("friction_surfaces", 1, 2), f.number("continuity_factor", 1, 2),
                    tuple(f.series("support_spans_modules")), f.integer("rails_per_row", 2, 6))
    coefficients = root.section("coefficients")
    limit = root.section("tilt_policy").raw("max_structure_uplift_kn", None)
    return Parameters(_climate(root.section("climate")), s.number("structure_height_m", 0, 200),
                      s.number("module_rise_m", 0, 10), _exposure(root.section("exposure")),
                      _table(coefficients, "local", _local_row), _table(coefficients, "global", _global_row),
                      _limits(root.section("figure_limits")), fixing, limit, root.section("output_text").data)
