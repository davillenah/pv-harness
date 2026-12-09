"""Comparison of inverter configurations and clipping estimate. Pure functions.

Same model as the module selection (FV-MC-03): a catalogue of candidates, eligibility, a ranking and the adopted one."""
import math
from dataclasses import dataclass, replace

import numpy as np

from pvharness.core.errors import SelectionError
from pvharness.shared import hourly, strings

STC_CELL_C = 25
NOCT_AMBIENT_C = 20
NOCT_IRRADIANCE = 800


@dataclass(frozen=True)
class Generator:
    modules: int
    pmax_w: float
    g_pmax_pct: float
    nmot_c: float
    cold_peak_w: float
    voc_cold_v: float = 0.0  # module voltages for the string window; 0 leaves the window unchecked
    vmp_cold_v: float = 0.0
    vmp_hot_v: float = 0.0


@dataclass(frozen=True)
class Energy:
    clipping_pct: float
    peak_dc_kw: float
    energy_kwh: float
    curtailed_kwh: float = 0.0  # energy an export limit would cut off, on the same mean-day basis


@dataclass(frozen=True)
class Evaluation:
    configuration: object
    modules: int
    dc_kwp: float
    ac_kw: float
    dc_max_kw: float
    ratio: float
    nominal: Energy
    boosted: Energy
    removed: int = 0  # modules left out in all: the declared ones and those that keep the strings identical
    windowed: bool = True  # every string stays inside the voltage window of the inverter

    @property
    def within_input_limit(self):
        return self.dc_kwp <= self.dc_max_kw

    def eligible(self, max_ratio, min_ratio=None):
        return (self.within_input_limit and self.windowed and self.ratio <= max_ratio
                and not self.configuration.removed_modules
                and (min_ratio is None or self.ratio >= min_ratio))


@dataclass(frozen=True)
class Sensitivity:
    """The adopted inverter model with the number of units that brings the DC/AC ratio closest to each target."""
    targets: tuple
    evaluation: Evaluation
    adopted: bool


@dataclass(frozen=True)
class Study:
    evaluations: dict
    adopted: str
    eligible: bool
    string_plan: tuple
    iac_nom_a: float
    iac_max_a: float
    unit_dc_use_pct: float
    unit_cold_dc_kw: float
    superseded: tuple = ()
    sensitivity: tuple = ()  # one Sensitivity per number of inverters around the DC/AC ratios asked for

    @property
    def chosen(self):
        return self.evaluations[self.adopted]


def dc_power(irradiance, ambient_c, generator, modules, losses):
    """DC power of the generator in kW for in-plane irradiance in kW/m2."""
    cell = ambient_c + losses.cell_rise_k + (generator.nmot_c - NOCT_AMBIENT_C) / NOCT_IRRADIANCE * irradiance * 1000
    derating = 1 + generator.g_pmax_pct / 100 * (cell - STC_CELL_C)
    return modules * generator.pmax_w / 1000 * irradiance * derating * losses.dc_factor


def annual_energy(days, months, generator, modules, losses, efficiency, ac_kw, dc_max_kw, boost, limit_kw=None):
    free = limited = peak = curtailed = 0.0
    for day, month in zip(days, months):
        power = dc_power(day.irradiance * boost, month["ta"], generator, modules, losses)
        peak = max(peak, float(power.max()))
        output = np.minimum(np.minimum(power, dc_max_kw) * efficiency, ac_kw)
        if limit_kw is not None:
            curtailed += float(np.maximum(output - limit_kw, 0).sum()) * day.step_h * month["days"]
        free += float(power.sum()) * day.step_h * efficiency * month["days"]
        limited += float(output.sum()) * day.step_h * month["days"]
    return Energy(max(0.0, (1 - limited / free) * 100), peak, limited, curtailed)


def evaluate(configuration, generator, months, days, losses, limit_kw=None):
    unit = configuration.inverter
    modules = generator.modules - configuration.removed_modules
    modules -= modules % int(unit.value("strings_per_mppt"))  # strings that share an MPPT are identical
    ac_kw = configuration.units * unit.value("pac_nom_kw")
    dc_max = configuration.units * unit.value("pdc_max_kw")
    efficiency = unit.value("efficiency_euro_pct") / 100
    dc_kwp = modules * generator.pmax_w / 1000

    def energy(boost):
        return annual_energy(days, months, generator, modules, losses, efficiency, ac_kw, dc_max, boost, limit_kw)

    return Evaluation(configuration, modules, dc_kwp, ac_kw, dc_max, dc_kwp / ac_kw, energy(1.0),
                      energy(losses.irradiance_boost), generator.modules - modules)


def peak_condition_dc_kw(evaluation, generator):
    """DC power in kW of the connected modules at the design peak irradiance and cold cell, without losses."""
    return evaluation.modules * generator.cold_peak_w / 1000


def sensitivity(chosen, ratios, generator, months, days, losses):
    """Evaluate the adopted inverter model at the unit counts that approach each target DC/AC ratio.

    The same ``evaluate`` as the comparison is used; the adopted configuration is always one row. Targets that
    lead to the same number of units share a row, because a whole number of inverters cannot reach every ratio.
    """
    configuration = chosen.configuration
    unit_kw = configuration.inverter.value("pac_nom_kw")
    targets = {}
    for ratio in ratios:
        targets.setdefault(max(1, round(chosen.dc_kwp / (ratio * unit_kw))), []).append(ratio)
    targets.setdefault(configuration.units, [])
    rows = []
    for units in sorted(targets, reverse=True):
        evaluation = chosen if units == configuration.units else evaluate(
            replace(configuration, id=f"{units}x", units=units), generator, months, days, losses)
        rows.append(Sensitivity(tuple(targets[units]), evaluation, units == configuration.units))
    return tuple(rows)


def superseded(evaluations):
    """Ids of configurations that remove modules the same inverters could take: they compare nothing."""
    def same(a, b):
        return (a.configuration.inverter.id, a.configuration.units) == (b.configuration.inverter.id,
                                                                        b.configuration.units)
    return tuple(k for k, e in evaluations.items() if e.configuration.removed_modules and any(
        not other.configuration.removed_modules and other.within_input_limit and same(e, other)
        for other in evaluations.values()))


def adopt(evaluations, max_ratio, min_ratio=None):
    """Eligible configurations first, then most energy, then more units (redundancy)."""
    admissible = [k for k, e in evaluations.items() if e.eligible(max_ratio, min_ratio)]
    candidates = (admissible or [k for k, e in evaluations.items() if e.within_input_limit and e.windowed]
                  or [k for k, e in evaluations.items() if e.within_input_limit])
    if not candidates:
        raise SelectionError("no inverter configuration accepts the generator; extend the catalogue")
    best = max(candidates, key=lambda k: (round(evaluations[k].nominal.energy_kwh),
                                          evaluations[k].configuration.units))
    return best, bool(admissible)


def fits_window(evaluation, plan, generator):
    """True when every string of the plan stays inside the voltage window of the inverter (as dc-design checks it)."""
    if not (generator.voc_cold_v and generator.vmp_cold_v and generator.vmp_hot_v):
        return True
    unit = evaluation.configuration.inverter
    longest = int(min(unit.value("vdc_max_v") // generator.voc_cold_v, unit.value("mppt_max_v") // generator.vmp_cold_v))
    shortest = max(math.ceil(unit.value("vfull_min_v") / generator.vmp_hot_v),
                   math.ceil(unit.value("mppt_min_v") / generator.vmp_hot_v))
    lengths = [n for inverter in plan for n in inverter]
    return shortest <= min(lengths) and max(lengths) <= longest


def arrangeable(evaluations, generator=None):
    """Split the evaluations into those whose modules can be arranged in strings and the reasons of the others.

    With the module voltages declared, a configuration whose strings leave the voltage window stays in the comparison
    but is marked not ``windowed``: it is adopted only when no other can be, and dc-design then reports the window.
    """
    kept, impossible = {}, {}
    for key, e in evaluations.items():
        unit = e.configuration.inverter
        try:
            plan = strings.plan(e.modules, strings.Inputs(e.configuration.units, int(unit.value("mppt_used")),
                                                          int(unit.value("strings_per_mppt"))))
        except SelectionError as error:  # a configuration the generator cannot feed is not a candidate
            impossible[key] = str(error)
            continue
        kept[key] = e if generator is None or fits_window(e, plan, generator) else replace(e, windowed=False)
    return kept, impossible


def run(parameters, plane, months, generator, limit_kw=None):
    days = [hourly.mean_day(month, plane) for month in months]
    evaluations = {c.id: evaluate(c, generator, months, days, parameters.losses, limit_kw)
                   for c in parameters.configurations}
    evaluations, impossible = arrangeable(evaluations, generator)
    if not evaluations:
        raise SelectionError("no inverter configuration can be arranged on the generator: "
                             + "; ".join(f"{k}: {v}" for k, v in impossible.items()))
    dropped = superseded(evaluations)
    evaluations = {k: e for k, e in evaluations.items() if k not in dropped}
    adopted, eligible = adopt(evaluations, parameters.max_dc_ac, parameters.min_dc_ac)
    chosen = evaluations[adopted]
    unit, units = chosen.configuration.inverter, chosen.configuration.units
    inputs = strings.Inputs(units, int(unit.value("mppt_used")), int(unit.value("strings_per_mppt")))
    plan = strings.plan(chosen.modules, inputs)
    largest = max(sum(inverter) for inverter in plan)
    return Study(evaluations, adopted, eligible, plan, units * unit.value("iac_nom_a"),
                 units * unit.value("iac_max_a"),
                 largest * generator.pmax_w / 1000 / unit.value("pdc_max_kw") * 100,
                 largest * generator.cold_peak_w / 1000, dropped,
                 sensitivity(chosen, parameters.sensitivity_ratios, generator, months, days, parameters.losses))
