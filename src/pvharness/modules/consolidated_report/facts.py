"""Values of the earlier studies that the wording may quote, as ``{name}`` fields."""
import math

from pvharness.core.errors import ParameterError
from pvharness.core.formatting import compact, grouped, number

MINUS = "−"


def _signed(value, decimals=6):
    return number(value, decimals).replace("-", MINUS)


def _difference(value, reference):
    percent = (round(value, 2) / round(reference, 2) - 1) * 100
    return percent


def _site(r, text):
    project, geometry, load = r["site.project"], r["structure.geometry"], r["load.profile"]
    return dict(client=project["client"], plant=project["site"], locality=project["locality"],
                province=project["province"], latitude=_signed(r["site.latitude"]),
                longitude=_signed(r["site.longitude"]), mount_height=compact(r["site.mount_height"]),
                length=compact(geometry["length_m"]), width=compact(geometry["width_m"]),
                area=compact(round(geometry["length_m"] * geometry["width_m"], 1)),
                load=load["name"].lower(), load_power=compact(load["power_kw"]))


def _solar(r, text):
    summary = r["solar.summary"]
    nasa = _difference(summary["poa_nasa"], summary["poa_daily"])
    annex = _difference(summary["poa_annex"], summary["poa_daily"])
    return dict(tilt=compact(r["array.tilt"]), azimuth=compact(r["array.azimuth"]), albedo=number(r["array.albedo"]),
                ghi_daily=number(summary["ghi_daily"]), poa_daily=number(summary["poa_daily"]),
                poa_yearly=grouped(summary["poa_yearly"]), gain=number(summary["gain_pct"], 1),
                database=summary["database"], first_year=summary["first_year"], last_year=summary["last_year"],
                nasa_diff=number(abs(nasa), 1), nasa_sense=text["higher" if nasa > 0 else "lower"],
                annex_diff=number(abs(annex), 1), annex_sense=text["higher" if annex > 0 else "lower"])


def _modules(r, text):
    sheet, mechanical = r["pv_module.datasheet"], r["pv_module.mechanical"]
    rating = r["wind.module_rating"]["rear_design_kpa"] if "wind.module_rating" in r else None
    rear = mechanical.get("rear_test_load_pa")
    return dict(brand=sheet["brand"], model=sheet["model"], pmax=compact(sheet["pmax_w"]), cells=sheet["cells"],
                size="{} × {} × {}".format(*[compact(round(sheet[k] * 1000, 1))
                                             for k in ("length_m", "width_m", "thickness_m")]),
                weight=number(sheet["weight_kg"], 1), system_voltage=compact(sheet["max_voltage_v"]),
                modules=r["inverter.modules"], kwp=number(r["inverter.dc_power"]),
                modules_supplied=r["layout.module_count"], kwp_supplied=number(r["layout.dc_power"]),
                total_mass=grouped(sheet["weight_kg"] * r["layout.module_count"]),
                rear_test="–" if rear is None else grouped(rear), rear="–" if rating is None else number(rating, 1),
                option=r["layout.option"], orientation=text["orientations"][r["layout.configuration"]],
                overhang=number(r["layout.overhang_per_side"]))


def _optional(r, name, decimals=1):
    return number(r[name], decimals) if name in r else "–"


WIND_FIELDS = ("suction_a", "suction_b", "suction_c", "speed", "exposure", "qh", "uplift", "uplift_strength",
               "downforce", "downforce_strength", "self_weight", "suction_max")


def _wind(r, text):
    # a study that was not made leaves a dash in the wording, and the report says it is open
    loss = dict(loss_min=_optional(r, "shading.obstacle_loss_min"), loss_max=_optional(r, "shading.obstacle_loss_max"),
                iam=_optional(r, "shading.incidence_loss"))
    if "wind.design_basis" not in r:
        return {**dict.fromkeys(WIND_FIELDS, "–"), **loss}
    zones, basis = r["wind.zones"], r["wind.design_basis"]
    values = {f"suction_{name.lower()}": number(zones[name]["suction_kpa"]) for name in ("A", "B", "C")}
    values.update(speed=compact(basis["speed_m_s"]), exposure=basis["exposure"],
                  qh=number(r["wind.velocity_pressure"] / 1000), uplift=grouped(r["wind.global_uplift"]),
                  uplift_strength=grouped(r["wind.global_uplift"] * basis["service_divisor"]),
                  downforce=grouped(r["wind.global_downforce"]),
                  downforce_strength=grouped(r["wind.global_downforce"] * basis["service_divisor"]),
                  self_weight=grouped(r["wind.self_weight"]), suction_max=number(r["wind.local_suction_max"]),
                  # a range exists only where obstacles were studied one by one
                  **loss)
    return values


def _earth_limit(r):
    """Only a TT arrangement has an electrode resistance limit: elsewhere the loop impedance is the criterion."""
    return math.floor(r["ac.max_earth_resistance"]) if "ac.max_earth_resistance" in r else "–"


def _electrical(r, text):
    unit, feeder, conditions = r["inverter.unit"], r["ac.feeder"], r["design.conditions"]
    plan = r["dc.string_plan"]
    lengths = sorted({n for inverter in plan for n in inverter}, reverse=True)
    joined = str(lengths[0]) if len(lengths) == 1 else (
        ", ".join(str(n) for n in lengths[:-1]) + f" {text['and_word']} {lengths[-1]}")
    return dict(
        ambient_max=compact(conditions["ambient_max_c"]),
        ambient_min=compact(conditions["ambient_min_c"]).replace("-", MINUS),
        grid=r["grid.profile"]["short"], earthing=feeder["earthing"], voltage=compact(feeder["voltage_v"]),
        icc=compact(feeder["short_circuit_ka"]), units=r["inverter.units"], inverter_brand=unit["brand"],
        inverter_model=unit["model"], power=compact(unit["pac_nom_kw"]), ac_power=compact(r["inverter.ac_power"]),
        ratio=number(r["inverter.dc_ac_ratio"]), inverter_height=compact(r["dc.inverter_height"]),
        clipping=number(r["inverter.clipping"]["nominal_pct"], 1), battery_min=compact(unit["battery_min_v"]),
        battery_max=compact(unit["battery_max_v"]), strings=sum(len(i) for i in plan), lengths=joined,
        mppt=unit["mppt_used"], voc=number(r["dc.voc_cold_max"], 0), vdc_max=compact(unit["vdc_max_v"]),
        section_dc=compact(r["dc.section"]), drop_dc=number(r["dc.drop_max_pct"]),
        section_ac=compact(feeder["section_mm2"]), feeder_length=compact(feeder["length_m"]),
        breaker=compact(feeder["breaker_a"]), rcd=compact(feeder["rcd_ma"]), drop_ac=number(r["ac.drop_max_pct"]),
        ct=r["ac.ct_ratio"], ra_max=_earth_limit(r))


def _self_use(r, text):
    """Share of the production a load takes in the window of the wording; a dash when no load was studied."""
    if "production.self_use" not in r:
        return "–"
    shares, window = r["production.self_use"], text["self_use_window"]
    if window not in shares:
        raise ParameterError(f"consolidated-report.output_text.self_use_window: {window!r} is not a window of "
                             f"production.self_use ({', '.join(shares)})")
    return number(shares[window] * 100, 0)


def _production(r, text):
    degradation = r["production.degradation"]
    energy = r["production.annual"]
    return dict(peff=number(r["production.effective_ac"], 1), pr=number(r["production.performance_ratio"], 3),
                energy=grouped(energy), energy_mwh=number(energy / 1000, 0),
                specific_yield=grouped(r["production.specific_yield"]), p90=grouped(r["production.p90"]),
                years=degradation["years"], last_energy=grouped(degradation["last_year_kwh"]),
                self_use=_self_use(r, text), window=text["self_use_window"])


def build(requirements, text):
    values = {}
    for part in (_site, _solar, _modules, _wind, _electrical, _production):
        values.update(part(requirements, text))
    return values
