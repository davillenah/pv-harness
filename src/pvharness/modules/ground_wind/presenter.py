"""Marker texts, checks and open matters of the wind study of a ground mounted array."""
from dataclasses import asdict
from pathlib import Path

from pvharness.core import language
from pvharness.core.formatting import bold, compact, number, table_row
from pvharness.core.storage import read_json
from pvharness.modules.ground_wind import domain
from pvharness.modules.ground_wind.code_data import code

ELEMENTS = ("module", "support", "row")


def words():
    return read_json(Path(__file__).parent / f"words.{language.current()}.json")


def _table(headers, rows, align=None):
    marks = align or [":---"] + [":---:"] * (len(headers) - 1)
    return "\n".join([table_row(*[bold(h) for h in headers]), "|" + "|".join(marks) + "|"] + [table_row(*r) for r in rows])


def module_check(results):
    """Largest normal design pressures on one module (zone 2) against its test loads over the safety factor."""
    combos = results.study.elements[0].combinations_kpa
    down = max(c[0] for c in combos.values())
    up = max(0.0, -min(c[1] for c in combos.values()))
    front, rear = results.front_design_kpa, results.rear_design_kpa
    return dict(down_kpa=down, up_kpa=up, front_kpa=front, rear_kpa=rear,
                down_ok=None if front is None else down <= front, up_ok=None if rear is None else up <= rear)


def open_matters(results, p=None):
    w, found = words()["open"], []
    failed = [limit for limit in results.study.limits if not limit.ok]
    if failed:
        found.append(w["scope"].format(limits=", ".join(words()["limits"][limit.key] for limit in failed)))
    if not results.snow_known:
        found.append(w["snow"])
    check = module_check(results)
    if check["down_ok"] is False or check["up_ok"] is False:
        found.append(w["module"])
    if check["down_ok"] is None or check["up_ok"] is None:
        found.append(w["test_loads"])
    if results.profile is not None and not results.profile.ok:
        found.append(w["profile"])
    if p is not None and p.clamps is not None and results.clamp_kn > p.clamps.capacity_kn:
        found.append(w["clamps"])
    if results.foundation is not None:
        verdicts = [z[k] for z in results.zones for k in ("tension_ok", "lateral_ok")]
        if False in verdicts:
            found.append(w["foundations"])
        if not results.zones or None in verdicts:
            found.append(w["foundation_tests"])
    return found


def _remaining(p, results, w):
    """The checks that still have no data or no method, named in the combinations section."""
    keys = [k for k, declared in (("profile", p.profile), ("clamps", p.clamps), ("foundations", p.foundations))
            if declared is None]
    if not keys:
        return ""
    names = [w["remaining"]["names"][k] for k in keys]
    joined = names[0] if len(names) == 1 else ", ".join(names[:-1]) + w["remaining"]["and"] + names[-1]
    return w["remaining"]["text_one" if len(names) == 1 else "text"].format(items=joined)


def _profile(p, results, w):
    c, said = results.profile, w["profile"]
    if c is None:
        return ""
    verdict = lambda ok: said["ok"] if ok else said["not_ok"]
    return said["text"].format(name=p.profile.name, source=p.profile.source, span=number(p.structure.support_spacing_m, 2),
                               per_row=p.profile.per_row, w=number(c.line_kn_m, 3), ws=number(c.service_kn_m, 3),
                               m=number(c.moment_knm, 3), mrd=number(c.moment_rd_knm, 3), v=number(c.shear_kn, 3),
                               vrd=number(c.shear_rd_kn, 3), d=number(c.deflection_mm, 1), dlim=number(c.deflection_limit_mm, 1),
                               ratio=compact(p.profile.deflection_ratio), m_ok=verdict(c.moment_knm <= c.moment_rd_knm),
                               v_ok=verdict(c.shear_kn <= c.shear_rd_kn), d_ok=verdict(c.deflection_mm <= c.deflection_limit_mm))


def _clamps(p, results, w):
    if results.clamp_kn is None:
        return ""
    said = w["clamps"]
    ok = results.clamp_kn <= p.clamps.capacity_kn
    return said["text"].format(n=p.clamps.per_module, t=number(results.clamp_kn, 3), cap=number(p.clamps.capacity_kn, 3),
                               source=p.clamps.source, ok=said["ok"] if ok else said["not_ok"])


def _foundations(p, results, w):
    f, said = results.foundation, w["foundations"]
    if f is None:
        return ""
    d = p.foundations
    text = said["one" if d.per_support == 1 else "two"].format(
        source=d.source, t=number(f.tension_kn, 2), h=number(f.lateral_kn, 2),
        d=number(d.post_spacing_m, 2) if d.post_spacing_m is not None else "")
    if not results.zones:
        return f"{text} {said['no_tests']}"
    verdict = lambda ok: "–" if ok is None else w["ok"] if ok else w["not_ok"]
    show = lambda v: "–" if v is None else number(v, 1)
    rows = [(z["name"], show(z["tension_test_kn"]), number(f.tension_kn, 2), verdict(z["tension_ok"]),
             show(z["lateral_test_kn"]), number(f.lateral_kn, 2), verdict(z["lateral_ok"])) for z in results.zones]
    return f"{text} {said['zones']}\n\n{_table(said['headers'], rows)}"


def _inputs(p, results, w):
    s, g, c = results.study, results.geometry, p.climate
    rows = [(w["inputs"]["speed"], "$V$", number(c.speed_m_s, 1), "m/s"),
            (w["inputs"]["exposure"], "-", c.exposure, "-"),
            (w["inputs"]["height"], "$h$", number(g.mean_height_m, 2), "m"),
            (w["inputs"]["kz"], "$K_z$", number(s.kz, 3), "-"),
            (w["inputs"]["kzt"], "$K_{zt}$", number(c.kzt, 2), "-"),
            (w["inputs"]["kd"], "$K_d$", number(c.kd, 2), "-"),
            (w["inputs"]["ke"], "$K_e$", number(s.ke, 3), "-"),
            (bold(w["inputs"]["qh"]), "$q_h$", bold(number(s.qh_pa, 0)), "N/m²"),
            (w["inputs"]["chord"], "$L_c$", number(g.chord_m, 2), "m"),
            (w["inputs"]["frequency"], "$n$", number(s.ns * c.speed_m_s / g.chord_m, 2) if results.frequency_known else "–", "Hz"),
            (w["inputs"]["ns"], "$N_s$", number(s.ns, 3), "-"),
            (w["inputs"]["damping"], "$\\beta$", number(p.structure.damping, 3), "-"),
            (w["inputs"]["a1_a2"], "$A_1$ / $A_2$", f"{number(s.a1_m2, 1)} / {number(s.a2_m2, 1)}", "m²")]
    return _table(w["inputs"]["headers"], rows, [":---", ":---:", ":---:", ":---:"])


def _limits(results, w):
    shown = {"chord": 2, "tilt": 1, "rows": 0, "blockage": 1}
    rows = []
    for limit in results.study.limits:
        bound = (f"≥ {compact(limit.low)}" if limit.high is None else f"≤ {compact(limit.high)}" if limit.low is None
                 else f"{compact(limit.low)} – {compact(limit.high)}")
        rows.append((w["limits"][limit.key], number(limit.value, shown.get(limit.key, 3)), bound,
                     w["ok"] if limit.ok else w["not_ok"]))
    return _table(w["limits"]["headers"], rows)


def _coefficients(results, w):
    rows = []
    for e in results.study.elements:
        for zone in domain.ZONES:
            n, m = e.gcn[zone], e.gcm[zone]
            rows.append((w["elements"][e.name], str(zone), number(e.area_m2, 2), number(n[0], 2), number(n[1], 2),
                         bold(number(sum(n), 2)), number(sum(m), 3), number(e.fn_kn[zone], 2), number(e.mc_knm[zone], 2)))
    return _table(w["coefficients"]["headers"], rows)


def _combinations(results, w):
    rows = []
    for e in results.study.elements:
        for name, (down, up) in e.combinations_kpa.items():
            rows.append((w["elements"][e.name], w["combinations"]["names"][name], number(down, 3), number(up, 3),
                         number(down * e.area_m2, 2), number(up * e.area_m2, 2)))
    return _table(w["combinations"]["headers"], rows)


def _zones(results, w):
    s = results.study
    key = "interior" if s.interior else "all_edge"
    return w["zones"][key].format(edge=number(s.edge_length_m, 2), rows=code()["zones"]["edge_rows"])


def _module(results, w):
    check, said = module_check(results), w["module_check"]
    if check["front_kpa"] is None or check["rear_kpa"] is None:
        return said["unknown"]
    verdict = lambda ok: said["ok"] if ok else said["not_ok"]
    return said["text"].format(down=number(check["down_kpa"], 3), front=number(check["front_kpa"], 3),
                               up=number(check["up_kpa"], 3), rear=number(check["rear_kpa"], 3),
                               factor=compact(results.safety_factor), down_ok=verdict(check["down_ok"]),
                               up_ok=verdict(check["up_ok"]))


def _support(results, w):
    e, a = results.study.elements[1], results.support
    return w["support"].format(span=number(e.area_m2 / results.geometry.chord_m, 2),
                               fn=number(e.fn_kn[2], 2), mc=number(e.mc_knm[2], 2), horizontal=number(a.horizontal_kn, 2),
                               uplift=number(max(0.0, a.uplift_kn), 2))


def markers(p, results):
    w = words()
    s = results.study
    open_list = open_matters(results, p)
    dead = w["dead"].format(module=number(results.module_kpa, 3), structure=number(p.structure.dead_load_kpa, 3),
                            total=number(s.dead_kpa, 3), source=p.structure.source)
    snow = (w["snow"].format(snow=number(s.snow_kpa, 3)) if results.snow_known else w["open"]["snow"])
    frequency = "" if results.frequency_known else w["no_frequency"]
    return {
        "BASIC_SPEED": number(p.climate.speed_m_s, 1),
        "SOURCES": w["sources"].format(climate=p.climate.source, structure=p.structure.source),
        "TABLE_INPUTS": _inputs(p, results, w), "TABLE_LIMITS": _limits(results, w),
        "SCOPE": w["scope_ok"] if s.inside else w["scope_not_ok"], "ZONES": _zones(results, w),
        "FREQUENCY_NOTE": frequency, "DAMPING_FACTOR": number(s.damping_factor, 3),
        "TABLE_COEFFICIENTS": _coefficients(results, w), "DEAD": dead, "SNOW": snow,
        "TABLE_COMBINATIONS": _combinations(results, w), "MODULE_CHECK": _module(results, w),
        "SUPPORT": _support(results, w), "REFERENCES": w["references"],
        "PROFILE": _profile(p, results, w), "CLAMPS": _clamps(p, results, w),
        "FOUNDATIONS": _foundations(p, results, w), "REMAINING": _remaining(p, results, w),
        "OPEN_MATTERS": "\n".join(f"- {m}" for m in open_list) if open_list else w["none"],
        "CONCLUSION": w["conclusion_open" if open_list else "conclusion_closed"],
    }


def record(results):
    s = results.study
    return dict(qh_pa=s.qh_pa, kz=s.kz, ke=s.ke, ns=s.ns, damping_factor=s.damping_factor, inside=s.inside,
                limits={l.key: dict(value=l.value, ok=l.ok) for l in s.limits},
                elements={e.name: dict(area_m2=e.area_m2, gcn={str(z): list(v) for z, v in e.gcn.items()},
                                       gcm={str(z): list(v) for z, v in e.gcm.items()},
                                       fn_kn={str(z): v for z, v in e.fn_kn.items()},
                                       mc_knm={str(z): v for z, v in e.mc_knm.items()},
                                       combinations_kpa={k: list(v) for k, v in e.combinations_kpa.items()})
                          for e in s.elements},
                module_check=module_check(results),
                support=None if results.support is None else asdict(results.support),
                foundation=None if results.foundation is None else asdict(results.foundation),
                foundation_zones=list(results.zones))
