"""Adapter: contract values published by earlier modules -> domain objects."""
from dataclasses import dataclass

from pvharness.core.errors import ParameterError
from pvharness.modules.electrical_design.dc import domain
from pvharness.shared import strings

REQUIRED_SHEET = ("voc_v", "vmp_v", "imp_a", "isc_a", "series_fuse_a", "g_pmax_pct", "g_voc_pct", "max_voltage_v")


@dataclass(frozen=True)
class Context:
    site: domain.Site
    datasheet: dict
    unit: dict
    conditions: dict
    electrical: dict
    module_count: int
    own_planes: bool = False  # some surface has a tilt or azimuth of its own


def build(r):
    sheet, electrical, unit = r["pv_module.datasheet"], r["pv_module.electrical"], r["inverter.unit"]
    missing = [name for name in REQUIRED_SHEET if sheet.get(name) is None]
    if missing:
        raise ParameterError(f"module {sheet['id']}: catalogue data missing for the DC design: {', '.join(missing)}")
    module = domain.Module(sheet["pmax_w"], sheet["vmp_v"], sheet["imp_a"], sheet["isc_a"], sheet["series_fuse_a"],
                           electrical["voc_cold"], electrical["vmp_cold"], electrical["vmp_hot"])
    inverter = domain.Inverter(unit["vdc_max_v"], unit["mppt_min_v"], unit["mppt_max_v"], unit["vfull_min_v"],
                               unit["mppt_current_a"], unit["mppt_isc_a"], int(unit["mppt_count"]),
                               int(unit.get("strings_per_mppt_used", unit["strings_per_mppt"])))
    conditions = r["design.conditions"]
    plan = strings.plan(r["inverter.modules"], strings.Inputs(int(r["inverter.units"]), int(unit["mppt_used"]),
                                                              int(unit.get("strings_per_mppt_used", unit["strings_per_mppt"]))))
    frame = r["layout.frame"]
    positions = tuple((p["area"], p["east_m"], p["north_m"]) for p in r["layout.placements"]) \
        if frame["user_defined"] else ()
    rows = int(r.get("layout.rows") or 1)
    per_row = -(-int(r["inverter.modules"]) // rows) if rows > 1 and not positions else 0
    site = domain.Site(module, inverter, plan, r["layout.pitch"], r["structure.geometry"]["length_m"],
                       conditions["current_factor"], positions, frame["row_bearing_deg"], r["site.mount_height"],
                       per_row=per_row, row_pitch_m=float(r.get("layout.row_pitch") or 0.0) if per_row else 0.0)
    own_planes = any("tilt_deg" in area for area in r.get("layout.areas", ()))
    return Context(site, sheet, unit, conditions, electrical, r["inverter.modules"], own_planes)
