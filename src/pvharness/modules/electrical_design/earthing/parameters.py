"""Design parameters of the earthing and protection. See docs/design-parameters.md."""
from dataclasses import dataclass

from pvharness.core.errors import ParameterError
from pvharness.core.parameters import ParameterReader
from pvharness.modules.electrical_design.earthing.families import family
from pvharness.shared import lightning


@dataclass(frozen=True)
class Lightning:
    """Data of the lightning risk R1 of the structure that holds the generator, one zone (shared/lightning.py)."""
    flash_density: float  # NG, flashes per km² and year
    flash_density_source: str
    length_m: object  # of the structure; None: derived from the layout of the array (ground mounting)
    width_m: object
    height_m: object
    location: str
    line_length_m: float
    line_installation: str
    line_type: str
    environment: str
    line_shield: str
    withstand_kv: float
    line_connection: str
    lps: str
    touch: tuple
    touch_line: tuple
    bonding: str
    surface: str
    fire_measures: str
    fire_risk: str
    special_hazard: str
    structure_type: str
    occupancy: float  # (nz / nt) · (tz / 8760)
    tolerable_r1: object = None  # a stricter value of the owner; None: the typical value of the standard
    separation: object = None  # Separation, required with an external LPS


@dataclass(frozen=True)
class Separation:
    lps_class: str
    down_conductors: int
    material: str
    length_m: float
    clearance_m: float  # actual distance between the LPS and the installation


@dataclass(frozen=True)
class Parameters:
    earthing_system: str
    rcd_ma: float
    touch_voltage_v: float
    required_earth_ohm: object = None  # a stricter requirement of the owner or the specification
    lightning: object = None  # Lightning; None: the lightning risk stays open
    masses_on_supply_earth: object = None  # survey fact: the masses join the earth of the supply neutral; None: unknown


def _lightning(root):
    if root.raw("lightning", None) is None:
        return None
    r = root.section("lightning")
    line, zone, protection = r.section("line"), r.section("zone"), r.section("protection")
    declared = r.raw("structure", None) is not None
    s = r.section("structure") if declared else None
    def keys(reader, key):
        value = reader.raw(key, ["none"])
        if not isinstance(value, list) or not value or not all(isinstance(v, str) for v in value):
            raise ParameterError(f"electrical-design.earthing.lightning.protection.{key}: a non-empty list of measures")
        return tuple(value)

    separation = None
    if protection.text("lps") != "none":
        if r.raw("separation", None) is None:
            raise ParameterError("electrical-design.earthing.lightning.separation: required with an external LPS")
        sep = r.section("separation")
        separation = Separation(sep.text("lps_class"), sep.integer("down_conductors", 1, 100), sep.text("material"),
                                sep.number("length_m", 0.1, 500), sep.number("clearance_m", 0, 100))
    found = Lightning(
        r.number("flash_density_km2_year", 0.01, 100), r.text("flash_density_source"),
        *((s.number("length_m", 0.5, 5000), s.number("width_m", 0.5, 5000), s.number("height_m", 0.1, 500))
          if declared else (None, None, None)),
        r.text("location"), line.number("length_m", 1, 1000), line.text("installation"), line.text("type"),
        line.text("environment"), line.text("shield"), line.number("withstand_kv", 1, 6), line.text("connection"),
        protection.text("lps"), keys(protection, "touch"), keys(protection, "touch_line"), protection.text("bonding"),
        zone.text("surface"), zone.text("fire_measures"), zone.text("fire_risk"), zone.text("special_hazard"),
        zone.text("structure_type"), zone.number("occupancy", 0, 1),
        None if r.raw("tolerable_r1", None) is None else r.number("tolerable_r1", 1e-9, 1e-3), separation)
    from dataclasses import replace
    # every key is checked before any calculation goes on; without a structure, with unit dimensions
    lightning.risk(found if declared else replace(found, length_m=1.0, width_m=1.0, height_m=1.0))
    if separation is not None:
        lightning.separation(separation.lps_class, separation.down_conductors, separation.material, separation.length_m)
    return found


def with_structure(found, length_m, width_m, height_m):
    """The lightning data with the dimensions of the array field when the inputs declare no structure."""
    from dataclasses import replace
    if found is None or found.length_m is not None:
        return found
    completed = replace(found, length_m=length_m, width_m=width_m, height_m=height_m)
    lightning.risk(completed)
    return completed


def parse(raw):
    root = ParameterReader(raw, "electrical-design.earthing")
    family(root.text("earthing_system"))  # refuse an arrangement without wording before calculating
    required = None if root.raw("required_earth_resistance_ohm", None) is None \
        else root.number("required_earth_resistance_ohm", 0.1, 10000)
    return Parameters(root.text("earthing_system"), root.number("rcd_ma", 1), root.number("touch_voltage_v", 1), required,
                      _lightning(root), _flag(root, "masses_on_supply_earth"))


def _flag(root, key):
    """An optional yes/no fact of the survey; None when it is not declared."""
    value = root.raw(key, None)
    if value is not None and not isinstance(value, bool):
        raise ParameterError(f"electrical-design.earthing.{key}: true or false")
    return value
