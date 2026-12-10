"""Texts of the integrated memo that belong to no single part: the general summary of the checks, its verdict and the
sections whose calculation method the harness does not have yet, which stay open (never taken as met)."""
from dataclasses import dataclass
from pathlib import Path

from pvharness.core import language
from pvharness.core.formatting import number, table_row
from pvharness.core.storage import read_json


@dataclass(frozen=True)
class Check:
    stage: str  # key of the stage in the words: dc, inverter, ac, earthing
    item: str  # key of the row in the words
    value: str
    limit: str
    status: str  # pass, fail, site (verified on site) or open (no calculation method yet)
    use: float = None  # share of the limit taken by the value (1 = at the limit), when both are numbers


# Sections of the memo without a calculation method in the harness yet (backlog CHG-204): their text says so, each one
# is a row of the summary table and an open matter that stops the issue of the memo.
OPEN = ("modules", "short_circuit", "selectivity", "raceways", "lightning", "communications")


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
                  study.worst_drop[study.section_mm2] / limit),
            Check("dc", "ampacity", f"{number(study.ampacity_a, 1)} A", f"≥ {number(study.design_current_a)} A",
                  status(study.ampacity_ok), study.design_current_a / study.ampacity_a)]


def _ac_checks(solved, marks):
    study, limit = solved.results.study, solved.parameters.feeder.max_drop_pct
    return [Check("ac", "coordination", f"{marks['AC_I_MAX']} ≤ {marks['AC_BREAKER']} ≤ {marks['AC_AMPACITY']} A",
                  "$I_b \\leq I_n \\leq I_z$", "pass" if study.coordinated else "fail",
                  study.breaker_a / study.cable.ampacity_a),
            Check("ac", "drop", f"{marks['AC_DV_PCT']} %", f"≤ {marks['AC_DV_LIMIT']} %",
                  "pass" if study.drop_ok else "fail", study.drop_pct / limit)]


def _earthing_checks(solved, marks):
    if not solved.results.study.resistance_limit:  # the resistance criterion belongs to TT only
        return []
    return [Check("earthing", "resistance", "-", f"≤ {marks['PE_RA_MAX']} Ω", "site")]


def checks(results, marks):
    """Every verification of the memo, in the order of the energy flow."""
    return [*_inverter_checks(results.of("inverter"), marks), *_dc_checks(results.of("dc"), marks),
            *_ac_checks(results.of("ac"), marks), *_earthing_checks(results.of("earthing"), marks)]


def words():
    return read_json(Path(__file__).parent / f"words.{language.current()}.json")


def open_checks(found):
    return [Check(found["open"][t]["stage"], t, "-", found["open"][t]["limit"], "open") for t in OPEN]


def open_matters():
    """One open matter per section without a calculation method."""
    found = words()
    return [found["open_blocker"].format(check=found["open"][t]["check"]) for t in OPEN]


class Presenter:
    def __init__(self, results, part_markers):
        self.words = words()
        self.checks = checks(results, part_markers) + open_checks(self.words)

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
        opened = {f"OPEN_{topic.upper()}": self.words["open"][topic]["text"] for topic in OPEN}
        return {"SUMMARY_TABLE": self._table(), "SUMMARY_VERDICT": self._verdict(), **opened}
