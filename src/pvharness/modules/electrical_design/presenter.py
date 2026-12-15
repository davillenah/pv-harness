"""Texts of the integrated memo that belong to no single part: the general summary of the checks, its verdict and the
sections whose calculation method the harness does not have yet, which stay open (never taken as met)."""
import math
from dataclasses import dataclass
from pathlib import Path

from pvharness.core import language
from pvharness.core.formatting import compact, number, table_row
from pvharness.core.storage import read_json
from pvharness.modules.electrical_design.ac import coordination
from pvharness.shared import lightning


@dataclass(frozen=True)
class Check:
    stage: str  # key of the stage in the words: dc, inverter, ac, earthing
    item: str  # key of the row in the words
    value: str
    limit: str
    status: str  # pass, fail, site (verified on site) or open (no calculation method yet)
    use: float = None  # share of the limit taken by the value (1 = at the limit), when both are numbers


# Sections of the memo without a calculation method in the harness yet (backlog CHG-204): their text says so, each one
# is a row of the summary table and an open matter that stops the issue of the memo. The short-circuit check leaves
# the list once its data are declared (`electrical-design.ac.fault`).
OPEN = ("short_circuit", "selectivity", "raceways", "lightning", "communications")


def fault_of(results):
    """The short-circuit study of the AC part, or None while its data are missing."""
    return results.of("ac").results.fault if results.has("ac") else None


def _ac_parameters(results):
    return results.of("ac").parameters if results.has("ac") else None


def resolved(topic, results):
    """A section leaves the open list once the data its check needs are declared."""
    if topic == "lightning":
        return results.has("earthing") and results.of("earthing").parameters.lightning is not None
    p = _ac_parameters(results)
    if p is None:
        return False
    return {"short_circuit": fault_of(results) is not None,
            "selectivity": p.selectivity is not None and fault_of(results) is not None,
            "raceways": bool(p.raceways),  # declared; the counts are resolved by the AC design
            "communications": p.communications is not None}.get(topic, False)


def open_topics(results):
    return tuple(t for t in OPEN if not resolved(t, results))


def _inverter_checks(solved, marks):
    p, study = solved.results.placed, solved.results.study
    chosen = study.evaluations[study.adopted]
    pdc_max = chosen.configuration.inverter.value("pdc_max_kw")
    window = f"{number(p.min_dc_ac)} – {number(p.max_dc_ac)}" if p.min_dc_ac is not None else f"≤ {number(p.max_dc_ac)}"
    return [Check("inverter", "ratio", marks["INV_RATIO"], window,
                  "pass" if chosen.eligible(p.max_dc_ac, p.min_dc_ac) else "fail", chosen.ratio / p.max_dc_ac),
            Check("inverter", "cold_dc", f"{marks['INV_COLD_DC']} kW", f"≤ {number(pdc_max, 1)} kW",
                  "pass" if study.unit_cold_dc_kw <= pdc_max else "fail", study.unit_cold_dc_kw / pdc_max)]


def _dc_checks(solved, marks):
    study, limit = solved.results.study, solved.results.parameters.cable.max_drop_pct
    inverter = solved.results.context.site.inverter
    imp = max(c.imp_a for c in study.channels)
    isc = max(c.isc_a for c in study.channels)
    status = lambda ok: "pass" if ok else "fail"
    voc = max(s.voc_cold_v for s in study.strings)
    return [Check("dc", "length", marks["DC_LENGTHS"], f"{marks['DC_N_MIN_FULL']} – {marks['DC_N_MAX']}",
                  status(study.voltages_ok)),
            Check("dc", "voc_cold", f"{marks['DC_STRING_VOC_COLD']} V", f"≤ {marks['DC_VDC_MAX']} V",
                  status(study.voltages_ok), voc / inverter.vdc_max_v),
            Check("dc", "mppt", f"{number(imp)} A / {number(isc)} A",
                  f"≤ {number(inverter.mppt_current_a, 0)} A / {number(inverter.mppt_isc_a, 0)} A",
                  status(study.currents_ok), max(imp / inverter.mppt_current_a, isc / inverter.mppt_isc_a)),
            Check("dc", "drop", f"{marks['DC_WORST_DROP']} %", f"≤ {number(limit, 1)} %", status(study.drop_ok),
                  study.drop_max_pct / limit),
            Check("dc", "ampacity", f"{number(study.ampacity_a, 1)} A", f"≥ {number(study.design_current_a)} A",
                  status(study.ampacity_ok), study.design_current_a / study.ampacity_a)]


def _ac_checks(solved, marks):
    study, limit = solved.results.study, solved.parameters.feeder.max_drop_pct
    return [Check("ac", "coordination", f"{marks['AC_I_MAX']} ≤ {marks['AC_BREAKER']} ≤ {marks['AC_AMPACITY']} A",
                  "$I_b \\leq I_n \\leq I_z$", "pass" if study.coordinated else "fail",
                  study.breaker_a / study.cable.ampacity_a),
            Check("ac", "drop", f"{marks['AC_DV_PCT']} %", f"≤ {marks['AC_DV_LIMIT']} %",
                  "pass" if study.drop_ok else "fail", study.drop_pct / limit),
            *_fault_checks(solved), *_coordination_checks(solved)]


def _coordination_checks(solved):
    p, fault, found = solved.parameters, solved.results.fault, []
    status = lambda ok: "pass" if ok else "fail"
    if p.selectivity is not None and fault is not None:
        found.append(Check("protection", "selectivity", f"{number(fault.total_ka, 1)} kA", f"≤ {compact(p.selectivity.limit_ka)} kA",
                           status(coordination.selectivity_ok(p.selectivity, fault.total_ka)),
                           fault.total_ka / p.selectivity.limit_ka))
    raceways = solved.results.raceways
    if raceways:
        worst = max(raceways, key=lambda r: r.fill_pct / r.fill_limit_pct)
        found.append(Check("raceway", "fill", f"{number(worst.fill_pct, 1)} %", f"≤ {compact(worst.fill_limit_pct)} %",
                           status(all(r.ok for r in raceways)), worst.fill_pct / worst.fill_limit_pct))
    if p.communications is not None:
        c = p.communications
        found.append(Check("control", "response", f"{compact(c.response_time_s)} s", f"≤ {compact(c.required_response_time_s)} s",
                           status(c.ok), c.response_time_s / c.required_response_time_s))
    return found


def selectivity_text(results, said):
    p, fault = results.of("ac").parameters, fault_of(results)
    ok = coordination.selectivity_ok(p.selectivity, fault.total_ka)
    return said["selectivity"]["text"].format(limit=compact(p.selectivity.limit_ka), source=p.selectivity.source,
                                              fault=number(fault.total_ka, 2)) + " " + \
        said["selectivity"]["pass" if ok else "fail"]


def raceways_text(results, said):
    w, raceways = said["raceways"], results.of("ac").results.raceways
    rows = [table_row(*[f"**{h}**" for h in w["headers"]]), "|:---|:---:|:---:|:---:|:---:|:---:|:---:|"]
    for r in raceways:
        size = (w["conduit"].format(diameter=compact(r.inner_diameter_mm)) if r.kind == "conduit" else
                w["tray"].format(width=compact(r.width_mm), depth=compact(r.depth_mm)))
        cables = ", ".join(w["cable"].format(count=count, diameter=compact(diameter)) for diameter, count in r.cables)
        rows.append(table_row(r.name, size, cables, number(r.cable_area_mm2, 0), number(r.area_mm2, 0),
                              f"{number(r.fill_pct, 1)} % / {compact(r.fill_limit_pct)} %",
                              f"**{said['status']['pass' if r.ok else 'fail']}**"))
    sources = "; ".join(sorted({r.limit_source for r in raceways}))
    return "\n\n".join([w["text"].format(source=sources), "\n".join(rows),
                         w["pass" if all(r.ok for r in raceways) else "fail"]])


def communications_text(results, said):
    w, c = said["communications"], results.of("ac").parameters.communications
    rows = [table_row(*[f"**{h}**" for h in w["headers"]]), "|:---|:---|"]
    values = (c.monitoring_link, c.fieldbus, f"{c.meter} ({w['class']} {c.meter_class})",
              f"{compact(c.response_time_s)} s", f"{compact(c.required_response_time_s)} s ({c.requirement_source})")
    rows += [table_row(name, value) for name, value in zip(w["rows"], values)]
    return "\n\n".join([w["text"], "\n".join(rows), w["pass" if c.ok else "fail"]])


def _fault_checks(solved):
    fault = solved.results.fault
    if fault is None:
        return []
    icu = min(solved.parameters.fault.breaking_capacity_ka, solved.parameters.protection.short_circuit_ka)
    section = solved.results.study.cable.section_mm2
    return [Check("ac", "breaking", f"{number(fault.total_ka, 1)} kA", f"≤ {compact(icu)} kA",
                  "pass" if fault.breaking_ok else "fail", fault.total_ka / icu),
            Check("ac", "thermal", f"{number(fault.min_section_mm2, 1)} mm²", f"≤ {compact(section)} mm²",
                  "pass" if fault.thermal_ok else "fail", fault.min_section_mm2 / section)]


def _scientific(value, decimals=2):
    """A positive value as mantissa · 10^exponent, in the notation of the memo."""
    if value <= 0:
        return "0"
    exponent = math.floor(math.log10(value))
    return f"{number(value / 10 ** exponent, decimals)}·10^{exponent}^"


def fault_text(results, said):
    """Text of the short-circuit section once its data are declared."""
    solved = results.of("ac")
    fault, data, cable = solved.results.fault, solved.parameters.fault, solved.results.study.cable
    w = said["fault"]
    energy = w["energy_declared"] if data.let_through_a2s is not None else w["energy_time"].format(
        time=compact(data.clearing_time_s))
    rows = [table_row(*[f"**{h}**" for h in w["headers"]]), "|:---|:---:|:---:|:---:|"]
    values = (("network", f"$I_{{k,{w['subscripts']['network']}}}$", number(fault.network_ka, 2), "kA"),
              ("inverters", f"$I_{{k,{w['subscripts']['inverters']}}}$", number(fault.inverters_ka, 2), "kA"),
              ("total", "$I_{k}$", number(fault.total_ka, 2), "kA"),
              ("icu", "$I_{cu}$", compact(data.breaking_capacity_ka), "kA"),
              ("head", f"$I_{{cu,{w['subscripts']['head']}}}$", compact(solved.parameters.protection.short_circuit_ka), "kA"),
              ("k", "$k$", number(fault.k, 1), "A·s^0,5^/mm²" if language.current() == "es" else "A·s^0.5^/mm²"),
              ("energy", "$I^2t$", _scientific(fault.let_through_a2s), "A²s"),
              ("minimum", "$S_{min}$", number(fault.min_section_mm2, 1), "mm²"),
              ("section", "$S$", compact(cable.section_mm2), "mm²"))
    rows += [table_row(w["rows"][key], symbol, value, unit) for key, symbol, value, unit in values]
    return "\n\n".join([w["intro"].format(network=w["basis"][fault.network_basis], source=data.available_source,
                                           energy=energy, material=w["materials"][data.material],
                                           insulation=data.insulation),
                         "\n".join(rows),
                         w["pass" if fault.breaking_ok and fault.thermal_ok else "fail"]])


def _earthing_checks(solved, marks):
    found = []
    if solved.results.study.resistance_limit:  # the resistance criterion belongs to TT only
        found.append(Check("earthing", "resistance", "-", f"≤ {marks['PE_RA_MAX']} Ω", "site"))
    return found + _lightning_checks(solved.results.lightning)


def _tolerable(declared):
    return declared.tolerable_r1 if declared.tolerable_r1 is not None else lightning.tolerable_r1()


def _lightning_checks(declared):
    if declared is None:
        return []
    found, limit = lightning.risk(declared), _tolerable(declared)
    checks = [Check("lightning", "risk", _scientific(found.r1, 1), f"≤ {_scientific(limit, 0)}",
                    "pass" if found.r1 <= limit else "fail", found.r1 / limit)]
    s = declared.separation
    if s is not None:
        distance = lightning.separation(s.lps_class, s.down_conductors, s.material, s.length_m)
        checks.append(Check("lightning", "separation", f"{number(distance, 2)} m", f"≤ {number(s.clearance_m, 2)} m",
                            "pass" if distance <= s.clearance_m else "fail",
                            distance / s.clearance_m if s.clearance_m else None))
    return checks


def lightning_text(results, said):
    """Text of the lightning section once its data are declared."""
    d, w = results.of("earthing").results.lightning, said["lightning"]
    found, limit = lightning.risk(d), _tolerable(d)
    rows = [table_row(*[f"**{h}**" for h in w["headers"]]), "|:---|:---:|:---:|"]
    values = (("ad", "$A_D$", f"{number(found.ad_m2, 0)} m²"), ("nd", "$N_D$", _scientific(found.nd, 2)),
              ("nl", "$N_L$", _scientific(found.nl, 2)), ("ra", "$R_A$", _scientific(found.ra, 2)),
              ("rb", "$R_B$", _scientific(found.rb, 2)), ("ru", "$R_U$", _scientific(found.ru, 2)),
              ("rv", "$R_V$", _scientific(found.rv, 2)), ("r1", "$R_1$", _scientific(found.r1, 2)),
              ("rt", "$R_T$", _scientific(limit, 0)))
    rows += [table_row(w["rows"][key], symbol, value) for key, symbol, value in values]
    parts = [w["text"].format(ng=number(d.flash_density, 2), source=d.flash_density_source,
                              length=number(d.length_m, 1), width=number(d.width_m, 1), height=number(d.height_m, 1),
                              line=number(d.line_length_m, 0), occupancy=number(d.occupancy, 3),
                              limit_basis=w["limit_declared" if d.tolerable_r1 is not None else "limit_typical"]),
             "\n".join(rows), w["pass" if found.r1 <= limit else "fail"]]
    s = d.separation
    if s is None:
        parts.append(w["no_lps"])
    else:
        distance = lightning.separation(s.lps_class, s.down_conductors, s.material, s.length_m)
        parts.append(w["separation"].format(lps=s.lps_class, n=s.down_conductors, material=w["materials"][s.material],
                                            length=number(s.length_m, 1), s=number(distance, 2),
                                            clearance=number(s.clearance_m, 2))
                     + " " + w["separation_pass" if distance <= s.clearance_m else "separation_fail"])
    parts.append(w["source"])
    return "\n\n".join(parts)


def checks(results, marks):
    """Every verification of the memo, in the order of the energy flow."""
    return [*_inverter_checks(results.of("inverter"), marks), *_dc_checks(results.of("dc"), marks),
            *_ac_checks(results.of("ac"), marks), *_earthing_checks(results.of("earthing"), marks)]


def words():
    return read_json(Path(__file__).parent / f"words.{language.current()}.json")


def open_checks(found, topics=OPEN):
    return [Check(found["open"][t]["stage"], t, "-", found["open"][t]["limit"], "open") for t in topics]


def open_matters(topics=OPEN):
    """One open matter per section without a calculation method."""
    found = words()
    return [found["open_blocker"].format(check=found["open"][t]["check"]) for t in topics]


class Presenter:
    topics = OPEN
    results = None
    def __init__(self, results, part_markers):
        self.words = words()
        self.results = results
        self.topics = open_topics(results)
        self.checks = checks(results, part_markers) + open_checks(self.words, self.topics)

    def _table(self):
        w = self.words
        rows = [table_row(*[f"**{h}**" for h in w["summary_headers"]]), "|:---|:---|:---:|:---:|:---:|"]
        rows += [table_row(w["stages"][c.stage], self._check(c.item), c.value, c.limit,
                           f"**{w['status'][c.status]}**") for c in self.checks]
        return "\n".join(rows)

    def _check(self, item):
        return self.words["checks"][item] if item in self.words["checks"] else self.words["open"][item]["check"]

    def _verdict(self):
        w = self.words
        failed = [f"{w['stages'][c.stage]}: {self._check(c.item)}" for c in self.checks if c.status == "fail"]
        if failed:
            return w["verdict_fail"].format(count=len(failed), items="; ".join(failed))
        site = sum(1 for c in self.checks if c.status == "site")
        pending = sum(1 for c in self.checks if c.status == "open")
        return w["verdict_pass"].format(
            passed=len(self.checks) - site - pending,
            site=(w["verdict_site"].format(count=site) if site else "")
            + (w["verdict_open"].format(count=pending) if pending else ""))

    def markers(self):
        opened = {f"OPEN_{topic.upper()}": self.words["open"][topic]["text"] for topic in self.topics}
        for topic, text in (("short_circuit", fault_text), ("selectivity", selectivity_text), ("lightning", lightning_text),
                            ("raceways", raceways_text), ("communications", communications_text)):
            if topic not in self.topics:
                opened[f"OPEN_{topic.upper()}"] = text(self.results, self.words)
        basis = self._short_circuit_basis() if getattr(self, "results", None) is not None else {}
        return {"SUMMARY_TABLE": self._table(), "SUMMARY_VERDICT": self._verdict(), **basis, **opened}

    def _short_circuit_basis(self):
        """One fault level in the memo: the head breaking capacity as an assumption while the fault is not
        calculated, the calculated total once it is (audit 2026-12-10)."""
        said, fault = self.words["basis_of_fault"], fault_of(self.results)
        icc = compact(self.results.of("ac").parameters.protection.short_circuit_ka) if self.results.has("ac") else "–"
        if fault is None:
            return {"SC_BASIS": said["assumed"].format(icc=icc), "SC_SUMMARY": said["assumed_row"].format(icc=icc)}
        values = dict(total=number(fault.total_ka, 2), network=number(fault.network_ka, 2),
                      inverters=number(fault.inverters_ka, 2), icc=icc)
        return {"SC_BASIS": said["calculated"].format(**values), "SC_SUMMARY": said["calculated_row"].format(**values)}
