"""Values that the wording of the matrix may quote, as ``{name}`` fields."""
import math

from pvharness.core.formatting import compact, grouped, number


def _site(r):
    project = r["site.project"]
    return dict(locality=project["locality"], province=project["province"], country=project["country"],
                mount_height=compact(r["site.mount_height"]))


def _equipment(r):
    sheet, unit, units = r["pv_module.datasheet"], r["inverter.unit"], r["inverter.units"]
    load = r["load.profile"]
    # the generator is what is connected to the inverters; what was supplied may be more
    return dict(kwp=number(r["inverter.dc_power"]), modules=r["inverter.modules"],
                kwp_supplied=number(r["layout.dc_power"]), modules_supplied=r["layout.module_count"], pmax=compact(sheet["pmax_w"]),
                module_brand=sheet["brand"], units=units, power=compact(unit["pac_nom_kw"]),
                ac_power=compact(units * unit["pac_nom_kw"]), vdc_max=compact(unit["vdc_max_v"]),
                load=load["name"].lower(), load_power=compact(load["power_kw"]))


def _earth_limit(r):
    """Only a TT arrangement has an electrode resistance limit: elsewhere the loop impedance is the criterion."""
    return math.floor(r["ac.max_earth_resistance"]) if "ac.max_earth_resistance" in r else "–"


def _electrical(r):
    feeder = r["ac.feeder"]
    return dict(voltage=compact(feeder["voltage_v"]), earthing=feeder["earthing"],
                breaker=compact(feeder["breaker_a"]), section_ac=compact(feeder["section_mm2"]),
                rcd=compact(feeder["rcd_ma"]), icc=compact(feeder["short_circuit_ka"]),
                drop_ac=number(r["ac.drop_max_pct"]), ra_max=_earth_limit(r),
                voc=number(r["dc.voc_cold_max"], 0), section_dc=compact(r["dc.section"]),
                current_factor=number(r["design.conditions"]["current_factor"]))


WIND_FIELDS = ("speed", "exposure", "gust", "suction", "rear", "uplift", "uplift_strength", "self_weight")


def _wind(r):
    if "wind.design_basis" not in r:  # the wind action was not studied: the wording quotes a dash
        return dict.fromkeys(WIND_FIELDS, "–")
    basis, rating = r["wind.design_basis"], r["wind.module_rating"]["rear_design_kpa"]
    return dict(speed=compact(basis["speed_m_s"]), exposure=basis["exposure"], gust=number(basis["gust"]),
                suction=number(r["wind.local_suction_max"]),
                rear="–" if rating is None else number(rating, 1),
                uplift=grouped(r["wind.global_uplift"]),
                uplift_strength=grouped(r["wind.global_uplift"] * basis["service_divisor"]),
                self_weight=grouped(r["wind.self_weight"]))


def build(requirements):
    values = {}
    for part in (_site, _equipment, _electrical, _wind):
        values.update(part(requirements))
    return values
