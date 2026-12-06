"""Catalogue of candidate modules: the data sheet fields every study of the module reads.

The module-fit study owns the catalogue: it validates the candidates and publishes them as plain values, and the
studies that need a candidate rebuild it with ``candidates_from``.
"""
from dataclasses import asdict, dataclass

from pvharness.core.errors import ParameterError

CHECKS = ("availability", "iec61215", "iec61730", "datasheet")
CHECK_STATES = ("yes", "declared", "pending", "no")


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


def candidate(reader):
    """One validated candidate from its section of the inputs."""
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


def parse_candidates(reader, owner):
    """The candidates of the inputs: at least one, with distinct identifiers."""
    found = tuple(candidate(item) for item in reader.items("candidates"))
    if not found:
        raise ParameterError(f"{owner}.candidates: at least one candidate is needed")
    if len({c.id for c in found}) != len(found):
        raise ParameterError(f"{owner}.candidates: duplicated id")
    return found


def to_data(candidates):
    """The candidates as the plain values that are published."""
    return [{**asdict(c), "urls": list(c.urls)} for c in candidates]


def candidates_from(data):
    """The candidates from the published values."""
    return tuple(Candidate(**{**item, "urls": tuple(item["urls"])}) for item in data)
