"""Marker texts and open matters of the site loads and foundations report."""
from pathlib import Path

from pvharness.core import language
from pvharness.core.formatting import compact, number, table_row
from pvharness.core.storage import read_json
from pvharness.modules.site_loads_foundations import domain


def words():
    return read_json(Path(__file__).parent / f"words.{language.current()}.json")


def _show(value, decimals=None):
    dash = words()["dash"]
    if value is None:
        return dash
    if isinstance(value, str):
        return value
    return compact(value) if decimals is None else number(value, decimals)


def _missing(check, w):
    return "; ".join(w["missing"][name] for name in check.missing)


def _snow_statement(check, w):
    v, text = check.values, w["statements"]
    if check.status == domain.OPEN:
        return text["snow_open"]
    key = "snow_pass" if check.status == domain.PASS else "snow_fail"
    return text[key].format(load=compact(v["load_pa"]), capacity=number(v["capacity_pa"], 0), test=compact(v["test_pa"]),
                            factor=compact(v["factor"]), utilisation=number(v["utilisation"] * 100, 1))


def _corrosion_statement(check, w):
    category = check.values.get("category")
    return w["statements"]["corrosion" if category else "corrosion_open"].format(category=category)


def _foundation_statement(check, w):
    if not check.values:
        return w["statements"]["foundation_open"]
    key = "foundation_by_wind" if check.values.get("by_wind") else "foundation"
    return w["statements"][key].format(installed=check.values["installed"])


def _water_statement(check, w):
    v, text = check.values, w["statements"]
    if v.get("clearance_m") is None:
        return text["water_open"]
    key = "water" if check.status == domain.PASS else "water_fail"
    return text[key].format(clearance=compact(v["clearance_m"]), freeboard=compact(v["freeboard_m"]))


def _dynamic_statement(check, w):
    v = check.values
    if v.get("behaviour") is None:
        return w["statements"]["dynamic_open"]
    return w["statements"][v["behaviour"]].format(frequency=compact(v["frequency_hz"]),
                                                  threshold=compact(v["threshold_hz"]))


STATEMENTS = {"snow": _snow_statement, "corrosion": _corrosion_statement, "foundation": _foundation_statement,
              "water": _water_statement, "dynamic": _dynamic_statement}


def checks_of(study):
    return {key: getattr(study, key) for key in STATEMENTS}


def open_matters(study):
    """What was not verified, and what failed, one sentence each."""
    w, found = words(), []
    for key, check in checks_of(study).items():
        subject = w["subjects"][key]
        if check.status == domain.FAIL:
            found.append(w["failed"].format(subject=subject, statement=STATEMENTS[key](check, w)))
        if check.missing:
            found.append(w["open"].format(subject=subject, missing=_missing(check, w)))
    return found


def _action_cells(action, w):
    return _show(action["test_kn"], 1), _show(action["demand_kn"], 2), w["status"][action["status"]]


def _zones_table(study, w):
    zones = study.foundation.values.get("zones")
    if not zones:
        return w["no_zones"]
    rows = [table_row(*[f"**{h}**" for h in w["zones_headers"]]), "|" + "|".join([":---:"] * len(w["zones_headers"])) + "|"]
    for z in zones:
        rows.append(table_row(z["name"], z["installed"], z["tested"], *_action_cells(z["tension"], w),
                              *_action_cells(z["lateral"], w)))
    return "\n".join(rows)


def _materials_table(parameters, w):
    if parameters.corrosion is None:
        return w["no_materials"]
    rows = [table_row(*[f"**{h}**" for h in w["materials_headers"]]), "|:---:|:---:|"]
    rows += [table_row(m.part, m.material) for m in parameters.corrosion.materials]
    return "\n".join(rows)


def _geotechnical(g, w):
    """The data of the geotechnical report, stated as received."""
    t = w["geotechnical"]
    if g is None:
        return t["missing"]
    parts = [t["report"].format(report=g.report, soil=g.soil)]
    parts += [t["groundwater"].format(depth=compact(g.groundwater_depth_m))] if g.groundwater_depth_m is not None else []
    parts += [t["bearing"].format(bearing=compact(g.allowable_bearing_kpa))] if g.allowable_bearing_kpa is not None else []
    parts += [t["aggressiveness"].format(text=g.aggressiveness)] if g.aggressiveness else []
    return " ".join(parts + [t["received"]])


def _sources(p, w):
    s = w["sources"]
    given = [(p.snow, "snow", lambda x: x.source), (p.corrosion, "corrosion", lambda x: x.source),
             (p.foundation, "actions", lambda x: x.actions_source), (p.foundation, "factor", lambda x: x.factor_source),
             (p.water, "flood", lambda x: x.flood_source), (p.dynamic, "threshold", lambda x: x.threshold_source),
             (p.geotechnical, "geotechnical", lambda x: x.source)]
    lines = [s[key].format(source=get(item)) for item, key, get in given if item and get(item)]
    return "\n".join(f"- {line}" for line in [s["module"], *lines])


def _snow_values(p, study):
    v = study.snow.values
    return {"SNOW_LOAD": _show(p.snow.load_pa if p.snow else None), "SNOW_SOURCE": _show(p.snow.source if p.snow else None),
            "FRONT_TEST": _show(v.get("test_pa")), "SNOW_CAPACITY": _show(v.get("capacity_pa"), 0),
            "SNOW_UTILISATION": _show(None if v.get("utilisation") is None else v["utilisation"] * 100, 1)}


def _foundation_values(p, study):
    f, v = p.foundation, study.foundation.values
    return {"FOUNDATION_KIND": _show(f.kind if f else None), "UPLIFT": _show(v.get("uplift_kn")),
            "LATERAL": _show(v.get("lateral_kn")), "ACTION_FACTOR": _show(v.get("factor")),
            "ACTIONS_SOURCE": _show(f.actions_source if f else None)}


def _water_dynamic_values(p, study):
    w, d, v = p.water, p.dynamic, study.water.values
    response = _show(None) if not d or d.response_value is None else f"{d.response_name}: {compact(d.response_value)} ({d.response_source})"
    return {"DRAINAGE": _show(w.drainage if w else None), "FLOOD_LEVEL": _show(v.get("flood_level_m")),
            "LIVE_HEIGHT": _show(v.get("live_height_m")), "FREEBOARD": _show(v.get("freeboard_m")),
            "CLEARANCE": _show(v.get("clearance_m"), 2), "FREQUENCY": _show(d.frequency_hz if d else None),
            "THRESHOLD": _show(d.threshold_hz if d else None), "RESPONSE": response}


def markers(parameters, study, module_name, safety_factor):
    w = words()
    statements = {f"{key.upper()}_STATEMENT": make(checks_of(study)[key], w) for key, make in STATEMENTS.items()}
    open_list = open_matters(study) + ([] if parameters.geotechnical else [w["geotechnical"]["open"]])
    statements["FOUNDATION_STATEMENT"] += "\n\n" + _geotechnical(parameters.geotechnical, w)
    return {
        "MODULE": module_name, "SAFETY_FACTOR": compact(safety_factor),
        **_snow_values(parameters, study), **_foundation_values(parameters, study),
        **_water_dynamic_values(parameters, study), **statements,
        "CORROSION_CATEGORY": _show(parameters.corrosion.category if parameters.corrosion else None),
        "CORROSION_SOURCE": _show(parameters.corrosion.source if parameters.corrosion else None),
        "TABLE_MATERIALS": _materials_table(parameters, w), "TABLE_ZONES": _zones_table(study, w),
        "SOURCES": _sources(parameters, w),
        "OPEN_MATTERS": "\n".join(f"- {m}" for m in open_list) if open_list else w["none"],
        "CONCLUSION": w["conclusion_open" if open_list else "conclusion_closed"],
    }
