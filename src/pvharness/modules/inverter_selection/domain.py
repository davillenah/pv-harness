"""Comparison of inverter configurations and clipping estimate. Pure functions.

Same model as the module selection (FV-MC-03): a catalogue of candidates, eligibility, a ranking and the adopted one."""
from dataclasses import dataclass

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


@dataclass(frozen=True)
class Energy:
    clipping_pct: float
    peak_dc_kw: float
    energy_kwh: float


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

    @property
    def within_input_limit(self):
        return self.dc_kwp <= self.dc_max_kw

    def eligible(self, max_ratio, min_ratio=None):
        return (self.within_input_limit and self.ratio <= max_ratio and not self.configuration.removed_modules
                and (min_ratio is None or self.ratio >= min_ratio))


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

    @property
    def chosen(self):
        return self.evaluations[self.adopted]


def dc_power(irradiance, ambient_c, generator, modules, losses):
    """DC power of the generator in kW for in-plane irradiance in kW/m2."""
    cell = ambient_c + losses.cell_rise_k + (generator.nmot_c - NOCT_AMBIENT_C) / NOCT_IRRADIANCE * irradiance * 1000
    derating = 1 + generator.g_pmax_pct / 100 * (cell - STC_CELL_C)
    return modules * generator.pmax_w / 1000 * irradiance * derating * losses.dc_factor


def annual_energy(days, months, generator, modules, losses, efficiency, ac_kw, dc_max_kw, boost):
    free = limited = peak = 0.0
    for day, month in zip(days, months):
        power = dc_power(day.irradiance * boost, month["ta"], generator, modules, losses)
        peak = max(peak, float(power.max()))
        output = np.minimum(np.minimum(power, dc_max_kw) * efficiency, ac_kw)
        free += float(power.sum()) * day.step_h * efficiency * month["days"]
        limited += float(output.sum()) * day.step_h * month["days"]
    return Energy(max(0.0, (1 - limited / free) * 100), peak, limited)


def evaluate(configuration, generator, months, days, losses):
    unit = configuration.inverter
    modules = generator.modules - configuration.removed_modules
    ac_kw = configuration.units * unit.value("pac_nom_kw")
    dc_max = configuration.units * unit.value("pdc_max_kw")
    efficiency = unit.value("efficiency_euro_pct") / 100
    dc_kwp = modules * generator.pmax_w / 1000

    def energy(boost):
        return annual_energy(days, months, generator, modules, losses, efficiency, ac_kw, dc_max, boost)

    return Evaluation(configuration, modules, dc_kwp, ac_kw, dc_max, dc_kwp / ac_kw, energy(1.0),
                      energy(losses.irradiance_boost))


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
    candidates = admissible or [k for k, e in evaluations.items() if e.within_input_limit]
    if not candidates:
        raise SelectionError("no inverter configuration accepts the generator; extend the catalogue")
    best = max(candidates, key=lambda k: (round(evaluations[k].nominal.energy_kwh),
                                          evaluations[k].configuration.units))
    return best, bool(admissible)


def run(parameters, plane, months, generator):
    days = [hourly.mean_day(month, plane) for month in months]
    evaluations = {c.id: evaluate(c, generator, months, days, parameters.losses) for c in parameters.configurations}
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
                 largest * generator.cold_peak_w / 1000, dropped)
