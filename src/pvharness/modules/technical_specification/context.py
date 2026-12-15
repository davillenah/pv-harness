"""Adapter: contract values published by earlier modules -> facts of the specification."""
from dataclasses import dataclass

from pvharness.core.formatting import compact, grouped, number
from pvharness.modules.technical_specification import domain


@dataclass(frozen=True)
class Context:
    design: domain.Design
    values: dict
    wind_basis: str = "none"  # wind_action, ground_wind, handover or none


def _equipment(r):
    sheet, unit = r["pv_module.datasheet"], r["inverter.unit"]
    return dict(
        N=str(r["inverter.modules"]), KWP=number(r["inverter.dc_power"]),
        MODULE=f"{sheet['brand']} {sheet['model']}", MODULE_POWER=compact(sheet["pmax_w"]),
        INVERTER=f"{unit['brand']} {unit['model']}", INVERTERS=str(r["inverter.units"]),
        INVERTER_KW=compact(unit["pac_nom_kw"]), AC_KW=compact(r["inverter.ac_power"]),
        VDC_MAX=compact(unit["vdc_max_v"]))


def _electrical(r):
    feeder = r["ac.feeder"]
    return dict(
        STRINGS=str(r["dc.string_count"]), DC_SECTION=compact(r["dc.section"]),
        VOC_COLD=number(r["dc.voc_cold_max"], 0), AC_SECTION=compact(feeder["section_mm2"]),
        BREAKER=compact(feeder["breaker_a"]), MAIN_BREAKER=compact(feeder["main_breaker_a"]),
        RCD=compact(feeder["rcd_ma"]), SHORT_CIRCUIT=compact(feeder["short_circuit_ka"]),
        EARTHING=feeder["earthing"], CT=r.get("ac.ct_ratio") or "–", TT_EARTH=number(r["earthing.max_resistance"], 0) if "earthing.max_resistance" in r else "–")


WIND_VALUES = ("WIND_SPEED", "EXPOSURE", "SUCTION", "UPLIFT", "DOWNFORCE", "SUCTION_STRENGTH", "UPLIFT_STRENGTH",
               "DOWNFORCE_STRENGTH", "REAR_TEST")


def wind_basis(r):
    """Where the wind loads of the tender come from: the wind action report, the structural report of a
    ground-mounted array, the structural engineer who receives the data sheet FV-HD-01, or nowhere."""
    if "wind.design_basis" in r:
        return "wind_action"
    if "ground_wind.module_check" in r:
        return "ground_wind"
    return "handover" if "handover.structural" in r else "none"


def module_capacity(r):
    """None while the module was not checked against the wind; a ground-mounted array is checked per module."""
    if "wind.module_capacity_ok" in r:
        return r["wind.module_capacity_ok"]
    check = r.get("ground_wind.module_check")
    if not check or check["down_ok"] is None or check["up_ok"] is None:
        return None
    return check["down_ok"] and check["up_ok"]


def _wind(r):
    if "wind.design_basis" not in r:  # the rows of global loads come only from the wind action report
        return dict.fromkeys(WIND_VALUES, "–")
    basis = r["wind.design_basis"]
    return dict(
        WIND_SPEED=compact(basis["speed_m_s"]), EXPOSURE=basis["exposure"],
        SUCTION=number(r["wind.local_suction_max"]), UPLIFT=grouped(r["wind.global_uplift"]),
        DOWNFORCE=grouped(r["wind.global_downforce"]),
        SUCTION_STRENGTH=number(r["wind.local_suction_max"] * basis["service_divisor"]),
        UPLIFT_STRENGTH=grouped(r["wind.global_uplift"] * basis["service_divisor"]),
        DOWNFORCE_STRENGTH=grouped(r["wind.global_downforce"] * basis["service_divisor"]),
        REAR_TEST=number(r["wind.required_rear_test_load"]))


def _site(r):
    project, structure = r["site.project"], r["structure.geometry"]
    return dict(
        CLIENT=project["client"], SITE=project["site"], LOCALITY=project["locality"], COUNTRY=project["country"],
        GRID=r["grid.profile"]["specification"], HEIGHT=compact(r["site.mount_height"]),
        TILT=compact(r["array.tilt"]), AZIMUTH=compact(r["array.azimuth"]),
        LENGTH=compact(structure["length_m"]), WIDTH=compact(structure["width_m"]),
        AMBIENT_MIN=compact(r["design.conditions"]["ambient_min_c"]),
        AMBIENT_MAX=compact(r["design.conditions"]["ambient_max_c"]))


def build(r):
    open_items = r.get("compliance.open_items")
    basis = wind_basis(r)
    design = domain.Design(module_capacity(r), r.get("earthing.max_resistance"), r.get("bom.pending_count"),
                           None if open_items is None else len(open_items), basis == "handover")
    return Context(design, {**_site(r), **_wind(r), **_equipment(r), **_electrical(r)}, basis)
