"""Electrical check, eligibility and selection. Pure functions: no files, no formatting.

The layout of every candidate comes from the module fit study; nothing is laid out here."""
from dataclasses import dataclass

from pvharness.core.errors import ParameterError, SelectionError
from pvharness.shared import thermal

ELECTRICAL_FIELDS = ("voc_v", "vmp_v", "isc_a", "g_pmax_pct", "g_voc_pct", "nmot_c")


@dataclass(frozen=True)
class Electrical:
    """Field names match the legacy interface read by the integrated electrical design (FV-MC-02)."""

    tc_max: float
    voc_cold: float
    vmp_hot: float
    p_hot: float
    p_cold: float
    p_pico_modulo: float
    isc_d: float
    n1500: int  # legacy names: modules per string at the system and at the alternative voltage
    n1000: int
    vmp_cold: float
    n_system: int = 0
    n_alternative: int = 0


@dataclass(frozen=True)
class Evaluation:
    layouts: dict
    best: str
    kwp: float
    electrical: Electrical
    eligible: bool

    @property
    def count(self):
        return self.layouts[self.best].count if self.best else 0


@dataclass(frozen=True)
class Selection:
    evaluations: dict
    ranking: tuple

    @property
    def selected(self):
        return self.ranking[0]


@dataclass(frozen=True)
class Rule:
    """Specification: one admissibility requirement."""

    name: str
    predicate: object

    def is_satisfied(self, candidate, best, electric, parameters):
        return bool(self.predicate(candidate, best, electric, parameters))


ELIGIBILITY_RULES = (
    Rule("availability verified", lambda c, best, e, p: c.checks["availability"] == "yes"),
    Rule("electrical data complete", lambda c, best, e, p: e is not None),
    Rule("one orientation fits", lambda c, best, e, p: best is not None),
    Rule("no failed check", lambda c, best, e, p: "no" not in c.checks.values()),
    Rule("system voltage supported", lambda c, best, e, p: c.max_voltage_v >= p.conditions.system_voltage_v),
    Rule("one module fits a string at the system voltage", lambda c, best, e, p: e is None or e.n_system >= 1),
    Rule("cold voltage below the equipment limit",
         lambda c, best, e, p: p.conditions.inverter_vdc_max_v is None or e is None
         or e.voc_cold <= p.conditions.inverter_vdc_max_v),
    Rule("mechanical capacity covers the design loads", lambda c, best, e, p: loads_covered(c, p.conditions)),
)


def mechanical_capacity(candidate, conditions):
    """Design load a module carries: the test load over the safety factor (None where the test load is unknown)."""
    def capacity(test):
        return test / conditions.load_safety_factor if isinstance(test, (int, float)) else None

    return dict(front=capacity(candidate.front_test_load_pa), rear=capacity(candidate.rear_test_load_pa))


def loads_covered(candidate, conditions):
    """True when no design load is given, or the module carries every one that is given."""
    capacity = mechanical_capacity(candidate, conditions)
    required = dict(front=conditions.design_load_front_pa, rear=conditions.design_load_rear_pa)
    return all(load is None or (capacity[side] is not None and capacity[side] >= load) for side, load in required.items())


def cell_temperature(candidate, k):
    """Maximum cell temperature: from the NMOT of the datasheet or from the heat-loss set of the mounting."""
    if k.thermal_model == "sapm":
        if k.thermal is None:
            raise ParameterError("conditions.thermal_set: the mounting has no default set, name one or give coefficients")
        return thermal.sapm_cell_c(k.thermal, k.irradiance_w_m2, k.ambient_max_c, k.wind_speed_m_s)
    return k.ambient_max_c + (candidate.nmot_c - k.nmot_ambient_c) / k.nmot_irradiance_w_m2 * k.irradiance_w_m2


def mpp_voltage_coefficient(candidate):
    """Temperature coefficient of Vmp in %/K, which datasheets seldom give: from Pmp = Vmp · Imp, with the current
    at the maximum power point following the short-circuit current, β_Vmp ≈ γ_Pmax − α_Isc; without α_Isc, γ_Pmax
    (α_Imp ≥ 0, so the real coefficient is not steeper). Both are steeper than β_Voc, so the hot Vmp is not
    overstated (R-093)."""
    current = getattr(candidate, "g_isc_pct", None)
    return candidate.g_pmax_pct - current if current is not None else candidate.g_pmax_pct


def electrical(candidate, conditions):
    """Electrical behaviour at design temperatures, or None when catalogue data is incomplete."""
    if any(getattr(candidate, name) is None for name in ELECTRICAL_FIELDS):
        return None
    c, k = candidate, conditions
    cell_max = cell_temperature(c, k) + k.mounting_temperature_rise_c

    def voltage(value, cell, coefficient=c.g_voc_pct):
        return value * (1 + coefficient / 100 * (cell - k.stc_cell_c))

    vmp_coefficient = mpp_voltage_coefficient(c)

    def power(cell):
        return c.pmax_w * (1 + c.g_pmax_pct / 100 * (cell - k.stc_cell_c))

    voc_cold = voltage(c.voc_v, k.ambient_min_c) * (1 + k.voc_irradiance_margin_pct / 100)
    if voc_cold <= 0:
        raise ParameterError(f"{c.id}: the open-circuit voltage at the minimum temperature is not positive")
    in_system, in_alternative = int(k.system_voltage_v // voc_cold), int(k.alternative_voltage_v // voc_cold)
    p_cold = power(k.cold_cell_c)
    return Electrical(tc_max=cell_max, voc_cold=voc_cold, vmp_hot=voltage(c.vmp_v, cell_max, vmp_coefficient),
                      p_hot=power(cell_max),
                      p_cold=p_cold, p_pico_modulo=p_cold * k.peak_irradiance_w_m2 / 1000,
                      isc_d=c.isc_a * k.current_factor, n1500=in_system, n1000=in_alternative,
                      vmp_cold=voltage(c.vmp_v, k.ambient_min_c, vmp_coefficient), n_system=in_system,
                      n_alternative=in_alternative)


def evaluate(candidate, layouts, parameters, rules=ELIGIBILITY_RULES):
    """Evaluation of one candidate from its layouts (orientation name -> layout) of the module fit."""
    admissible = [name for name, item in layouts.items() if item.admissible]
    best = max(admissible, key=lambda name: layouts[name].kwp) if admissible else None
    electric = electrical(candidate, parameters.conditions)
    eligible = all(rule.is_satisfied(candidate, best, electric, parameters) for rule in rules)
    return Evaluation(layouts, best, layouts[best].kwp if best else 0.0, electric, eligible)


def select(parameters, fits):
    """Eligible first, then fitting, then the highest installable power, then the lowest module weight.

    ``fits`` maps every candidate identifier to its layouts, as the module fit study measured them."""
    evaluations = {c.id: evaluate(c, fits[c.id], parameters) for c in parameters.candidates}
    weights = {c.id: c.weight_kg for c in parameters.candidates}
    ranking = tuple(sorted(evaluations, key=lambda k: (not evaluations[k].eligible, evaluations[k].best is None,
                                                       -evaluations[k].kwp, weights[k], k)))
    if not evaluations[ranking[0]].eligible:
        raise SelectionError("no eligible candidate: check availability, geometry and system voltage")
    return Selection(evaluations, ranking)


def weighted_scores(matrix):
    weights = matrix["weights"]
    if not weights or sum(weights) <= 0:
        raise ParameterError("score_matrix.weights: positive numbers are needed")
    return {k: sum(s * w for s, w in zip(v, weights)) / sum(weights) for k, v in matrix["scores"].items()}
