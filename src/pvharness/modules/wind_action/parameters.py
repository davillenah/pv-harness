"""Design parameters of the wind study."""
from dataclasses import dataclass

from pvharness.core.errors import ParameterError
from pvharness.core.parameters import ParameterReader

ZONES = ("G", "A", "B", "C")


@dataclass(frozen=True)
class Climate:
    speed_m_s: float
    directionality: float
    topography: float
    importance: float
    gust: float
    air_factor: float


@dataclass(frozen=True)
class Exposure:
    adopted: str
    heights_m: tuple
    categories: dict


@dataclass(frozen=True)
class Fixing:
    friction_coefficient: float
    accessory_load_kpa: float
    pressure_center_fraction: float
    continuity_factor: float
    support_spans_modules: tuple
    rails_per_row: int
    safety_factor: float


@dataclass(frozen=True)
class Parameters:
    climate: Climate
    structure_height_m: float
    module_rise_m: float
    exposure: Exposure
    coefficients: dict
    fixing: Fixing
    max_structure_uplift_kn: object
    text: dict


def _coefficients(reader):
    table = {}
    for key, zones in reader.data.items():
        row = {}
        for zone in ZONES:
            values = zones.get(zone) if isinstance(zones, dict) else None
            if not isinstance(values, list) or len(values) != 3:
                raise ParameterError(f"wind-action.coefficients.{key}.{zone}: three values expected")
            row[zone] = tuple(float(v) for v in values)
        table[float(key)] = row
    if len(table) < 2:
        raise ParameterError("wind-action.coefficients: at least two tilt angles are required")
    return dict(sorted(table.items()))


def _exposure(reader):
    categories = {k: tuple(v) for k, v in reader.section("categories").data.items()}
    heights = tuple(reader.series("heights_m", 2))
    adopted = reader.text("adopted")
    if adopted not in categories or heights[0] >= heights[1]:
        raise ParameterError("wind-action.exposure: unknown category or heights not increasing")
    return Exposure(adopted, heights, categories)


def parse(raw):
    root = ParameterReader(raw, "wind-action")
    c, f, s = root.section("climate"), root.section("fixing"), root.section("site")
    climate = Climate(c.number("basic_speed_m_s", 1, 120), c.number("directionality_factor", 0.1, 1.5),
                      c.number("topography_factor", 0.1, 5), c.number("importance_factor", 0.1, 2),
                      c.number("gust_factor", 0.1, 2), c.number("pressure_constant", 0.1, 1))
    fixing = Fixing(f.number("friction_coefficient", 0, 1), f.number("accessory_load_kpa", 0, 2),
                    f.number("pressure_center_fraction", 0, 1), f.number("continuity_factor", 1, 2),
                    tuple(f.series("support_spans_modules")), f.integer("rails_per_row", 2, 6),
                    f.number("safety_factor", 1, 3))
    limit = root.section("tilt_policy").raw("max_structure_uplift_kn", None)
    return Parameters(climate, s.number("structure_height_m", 0, 200), s.number("module_rise_m", 0, 10),
                      _exposure(root.section("exposure")), _coefficients(root.section("coefficients")), fixing,
                      limit, root.section("output_text").data)
