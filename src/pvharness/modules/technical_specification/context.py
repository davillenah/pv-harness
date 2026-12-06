"""Adapter: contract values published by earlier modules -> facts of the specification."""
from dataclasses import dataclass

from pvharness.core.formatting import compact, grouped, number
from pvharness.modules.technical_specification import domain


@dataclass(frozen=True)
class Context:
    design: domain.Design
    values: dict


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
        EARTHING=feeder["earthing"], CT=r["ac.ct_ratio"], TT_EARTH=number(r["ac.max_earth_resistance"], 0) if "ac.max_earth_resistance" in r else "–")


WIND_VALUES = ("WIND_SPEED", "EXPOSURE", "SUCTION", "UPLIFT", "DOWNFORCE", "SUCTION_STRENGTH", "UPLIFT_STRENGTH",
               "DOWNFORCE_STRENGTH", "REAR_TEST")


def _wind(r):
    if "wind.design_basis" not in r:  # the wind action was not studied: the specification says so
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
    design = domain.Design(r.get("wind.module_capacity_ok"), r.get("ac.max_earth_resistance"), r.get("bom.pending_count"),
                           None if open_items is None else len(open_items))
    return Context(design, {**_site(r), **_wind(r), **_equipment(r), **_electrical(r)})
