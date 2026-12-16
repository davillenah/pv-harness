"""Performance ratio, monthly production, uncertainty, degradation and self-use. Pure functions."""
import math
from dataclasses import dataclass

import numpy as np

STC_CELL_C = 25
NOCT_AMBIENT_C = 20
NOCT_IRRADIANCE = 800
HOURS_PER_YEAR = 8760


@dataclass(frozen=True)
class System:
    """Everything received from the earlier studies."""

    months: tuple
    poa_daily: float
    kwp: float
    g_pmax_pct: float
    nmot_c: float
    obstacle_loss_pct: float
    incidence_loss_pct: float
    dc_loss_pct: float
    ac_loss_pct: float
    inverter_efficiency: float
    ac_kw: float
    clipping_pct: float
    clipping_boost_pct: float
    peak_dc_kw: float  # array at the design peak condition (cold cell, peak irradiance), not a mean-day profile peak
    peak_dc_boost_kw: float
    rows_loss_pct: object = None  # shade between rows, when a study of it exists
    export_limit_kw: object = None  # declared export limit, when the project exports and declares one
    curtailed_pct: object = None  # share of the inverter output an export limit cuts, from the mean-day profiles
    profiles: object = None  # per month, hourly irradiance of the mean day on the plane in W/m2; None: sinusoidal day
    bifacial_gain_pct: object = None  # energy of the rear face in % of the front, for bifacial modules


@dataclass(frozen=True)
class Curtailment:
    """Energy an export limit cuts off. The share comes from the mean-day hourly profiles of the inverter study."""
    limit_kw: float
    without_kwh: float
    curtailed_kwh: float
    curtailed_pct: float
    after_load: bool = False  # True: the limit acts on the export left after the declared 24 h load

    @property
    def with_kwh(self):
        return self.without_kwh - self.curtailed_kwh


def curtailment(system, energy, energy_day=None, profile_kw=()):
    """The annual production before degradation, with and without the export limit, or None when no limit applies.

    With a declared 24 h load the limit acts on the export only, hour by hour on the mean day of every month:
    Σ max(P_pv − P_load − P_limit, 0). Without it, the share of the inverter study, where the limit acts on the whole
    AC output, is an upper bound."""
    if system.export_limit_kw is None or system.curtailed_pct is None:
        return None
    if profile_kw and energy_day is not None:
        cut = sum(month["days"] * sum(max(day * share - load - system.export_limit_kw, 0.0)
                                      for share, load in zip(hourly_share(month["N"]), profile_kw))
                  for month, day in zip(system.months, energy_day))
        return Curtailment(system.export_limit_kw, energy, cut, cut / energy * 100, True)
    return Curtailment(system.export_limit_kw, energy, energy * system.curtailed_pct / 100, system.curtailed_pct)


def first_year_applied_pct(parameters):
    """First-year degradation left to apply: a data sheet's first-year figure includes the light-induced degradation,
    which the loss cascade already holds, so it is not counted twice."""
    lid = parameters.losses.lid_pct
    first = parameters.degradation.first_year_pct
    return first if lid is None else max(first - lid, 0.0)


@dataclass(frozen=True)
class Study:
    fixed_losses: tuple
    thermal: tuple
    pr_months: tuple
    energy_months: tuple
    energy_day: tuple
    energy_before_clipping: float
    energy: float
    pr_before_clipping: float
    pr: float
    plane_yearly: float
    specific_yield: float
    thermal_yearly_pct: float
    effective_ac_kw: float
    effective_boost_kw: float
    sigma_pct: float
    exceedance: dict
    yearly: tuple
    accumulated: float
    self_use: dict
    capacity_factor_pct: float
    curtailment: object = None

    @property
    def best_month(self):
        return self.energy_day.index(max(self.energy_day))

    @property
    def worst_month(self):
        return self.energy_day.index(min(self.energy_day))


SINUSOID_STEPS = 96


def day_profile(month, profile=None):
    """Hourly irradiance of the mean day in W/m2: the one given, or a sinusoidal day of the length of the month's day."""
    if profile is not None:
        return np.asarray(profile, dtype=float)
    length = month["N"]
    hours = (np.arange(SINUSOID_STEPS) + 0.5) * length / SINUSOID_STEPS
    return math.pi * month["HT"] * 1000 / (2 * length) * np.sin(math.pi * hours / length)


def thermal_loss(month, system, thermal, profile=None):
    """Fraction of the energy lost to cell temperature in one month, weighted by the irradiance of every hour.

    The cell is hottest when the sun is strongest, which is when most energy is made: a loss taken at the mean
    irradiance of the day understates it. Below the reference cell temperature there is no gain.
    """
    irradiance = day_profile(month, profile) * thermal.operating_irradiance_factor
    cell = month["ta"] + thermal.day_temperature_rise_k + (system.nmot_c - NOCT_AMBIENT_C) / NOCT_IRRADIANCE * irradiance
    lost = abs(system.g_pmax_pct) / 100 * np.maximum(cell - STC_CELL_C, 0.0)
    return float((irradiance * lost).sum() / irradiance.sum())


def fixed_losses(parameters, system):
    losses = parameters.losses
    rows = () if system.rows_loss_pct is None else (("rows", system.rows_loss_pct),)
    gain = getattr(system, "bifacial_gain_pct", None)
    rear = () if gain is None else (("bifacial", -gain),)  # a gain: a negative loss of the cascade
    before = (*rear, *rows, ("soiling", losses.soiling_pct), ("snow", getattr(losses, "snow_pct", None)),
              ("spectral", getattr(losses, "spectral_pct", None)), ("mismatch", losses.mismatch_pct),
              ("obstacles", system.obstacle_loss_pct), ("incidence", system.incidence_loss_pct),
              ("low_light", None if getattr(parameters, "low_light", None) is None else
               low_light_loss(parameters.low_light, system.months, getattr(system, "profiles", None))),
              *((key, getattr(losses, f"{key}_pct", None)) for key in ("lid", "letid", "quality")),
              ("dc", _cable(parameters, system, system.dc_loss_pct, "dc")))
    before = tuple((name, value) for name, value in before if value is not None)
    after = (("inverter", _inverter_loss(parameters, system, before)), ("ac", _cable(parameters, system, system.ac_loss_pct, "ac")),
             *((key, getattr(losses, f"{key}_pct", None)) for key in ("unavailability", "auxiliary")),
             ("other", losses.other_pct))
    return before + tuple((name, value) for name, value in after if value is not None)


def cable_load_factor(months, profiles, kwp, rated_kw, limit_kw=None):
    """Σ P² / (P_rated · Σ P) over every hour of the mean day of every month, with P = P_STC · G/1000.

    A cable loss given at rated power falls with the square of the current: over the year it is the rated loss
    times this factor. On the AC side the power is clipped at the inverter rating, ``limit_kw``.
    """
    squares = total = 0.0
    for month, profile in zip(months, profiles):
        power = kwp * day_profile(month, profile) / 1000
        power = power[power > 0]
        if limit_kw is not None:
            power = np.minimum(power, limit_kw)
        squares += month["days"] * float((power ** 2).sum())
        total += month["days"] * float(power.sum())
    return squares / (rated_kw * total) if total else 0.0


def _cable(parameters, system, rated_pct, side):
    """The cable loss of one side: at rated power, or weighted hour by hour when the project asks for it."""
    if rated_pct is None or getattr(parameters, "cable_losses", "rated") != "hourly":
        return rated_pct
    profiles = getattr(system, "profiles", None) or (None,) * len(system.months)
    if side == "dc":
        return rated_pct * cable_load_factor(system.months, profiles, system.kwp, system.kwp)
    return rated_pct * cable_load_factor(system.months, profiles, system.kwp, system.ac_kw, system.ac_kw)


def _inverter_loss(parameters, system, before):
    """The catalogue efficiency, or the part-load curve when declared (CHG-150)."""
    curve = getattr(parameters, "inverter_curve", None)
    if curve is None:
        return (1 - system.inverter_efficiency) * 100
    profiles = getattr(system, "profiles", None) or (None,) * len(system.months)
    dc = math.prod(1 - value / 100 for _, value in before)
    factors = tuple((1 - thermal_loss(m, system, parameters.thermal, profile)) * dc
                    for m, profile in zip(system.months, profiles))
    return inverter_curve_loss(curve, system.months, profiles, system.kwp, system.ac_kw, factors)


# Losses that act before the inverter input, listed first in the chain: E_dc is the energy at the output of the DC
# field, the value of the cascade after the DC cables.
# The inverter, the AC cables, unavailability, auxiliary consumption and the other losses of the project act after it.
DC_SIDE = ("bifacial", "rows", "soiling", "snow", "spectral", "mismatch", "obstacles", "incidence", "low_light", "dc",
           "lid", "letid", "quality")


def low_light_coefficients(points):
    """k1, k2 of the irradiance term of the PVGIS model, η_rel(S) = 1 + k1 ln S + k2 (ln S)², S = G / 1000
    (Huld et al. 2011, as given by Driesse and Stein, SAND2020-3877, eq. 14 with dT = 0), fitted by least squares to
    the declared points; with one point only k1 is fitted."""
    x = np.log(np.array([g for g, _ in points]) / 1000)
    y = np.array([eta / 100 - 1 for _, eta in points])
    if len(points) == 1:
        return float(y[0] / x[0]), 0.0
    k, *_ = np.linalg.lstsq(np.column_stack([x, x * x]), y, rcond=None)
    return float(k[0]), float(k[1])


def low_light_loss(low_light, months, profiles=None):
    """Annual loss, in %, of the relative efficiency weighted by the hourly irradiance of the plane on the mean day
    of every month: 1 − Σ G·η_rel(G) / Σ G (the energy of the PVGIS model, P = G/1000 · A · η_nom · η_rel)."""
    k1, k2 = low_light_coefficients(low_light.points)
    profiles = profiles or (None,) * len(months)
    made = total = 0.0
    for month, profile in zip(months, profiles):
        g = day_profile(month, profile)
        g = g[g > 0]
        s = np.log(g / 1000)
        made += month["days"] * float((g * (1 + k1 * s + k2 * s * s)).sum())
        total += month["days"] * float(g.sum())
    return (1 - made / total) * 100


def inverter_curve_loss(curve, months, profiles, kwp, ac_kw, dc_factors):
    """Annual inverter loss, in %, from its part-load curve: 1 − Σ P·η(P/P_ac) / Σ P over every hour of the mean day
    of every month, with P = P_STC · G/1000 times the DC-side factor of the month (thermal and DC losses). The load is
    taken as P over the AC rating; outside the declared points the nearest efficiency holds (linear in between)."""
    loads = np.array([load for load, _ in curve.points]) / 100
    efficiency = np.array([eta for _, eta in curve.points]) / 100
    made = total = 0.0
    for month, profile, factor in zip(months, profiles, dc_factors):
        power = kwp * day_profile(month, profile) / 1000 * factor
        power = power[power > 0]
        made += month["days"] * float((power * np.interp(power / ac_kw, loads, efficiency)).sum())
        total += month["days"] * float(power.sum())
    return (1 - made / total) * 100


def dc_energy(system, study):
    """Monthly energy at the output of the DC field: reference energy times the thermal and DC-side losses."""
    dc = math.prod(1 - value / 100 for key, value in study.fixed_losses if key in DC_SIDE)
    return tuple(system.kwp * m["HT"] * m["days"] * (1 - t) * dc for m, t in zip(system.months, study.thermal))


def cascade(system, study):
    """Energy left after each loss of the chain, from the reference energy P_STC · Σ H_T · d: thermal loss first,
    then the fixed losses in their order and the clipping last. The last value is the delivered energy."""
    energy = system.kwp * sum(m["HT"] * m["days"] for m in system.months)
    steps = [("reference", None, energy)]
    for key, value in (("thermal", study.thermal_yearly_pct), *study.fixed_losses, ("clipping", system.clipping_pct)):
        energy *= 1 - value / 100
        steps.append((key, value, energy))
    return steps


def hourly_share(day_length_h):
    """Share of the daily energy in each clock hour of solar time for the sinusoidal day centred at noon: the
    integral of sin(π (t − t_rise) / N) over the hour, divided by its integral over the day (2 N / π)."""
    rise = 12 - day_length_h / 2
    share = []
    for hour in range(24):
        a, b = (min(max(t - rise, 0.0), day_length_h) for t in (hour, hour + 1))
        share.append((math.cos(math.pi * a / day_length_h) - math.cos(math.pi * b / day_length_h)) / 2)
    return share


def load_balance(system, study, profile_kw):
    """Hourly balance of the declared 24 h load against the mean PV power of every month (the month's daily energy
    spread over the sinusoidal day). Returns the annual mean PV power per hour, the self-consumed and surplus energy
    per year and the energy the grid supplies, all summed month by month."""
    pv_mean = [0.0] * 24
    used = surplus = 0.0
    for month, day in zip(system.months, study.energy_day):
        pv = [day * s for s in hourly_share(month["N"])]
        for hour in range(24):
            pv_mean[hour] += pv[hour] * month["days"] / 365
        used += month["days"] * sum(min(p, load) for p, load in zip(pv, profile_kw))
        surplus += month["days"] * sum(max(p - load, 0.0) for p, load in zip(pv, profile_kw))
    demand = sum(profile_kw) * sum(m["days"] for m in system.months)
    return pv_mean, used, surplus, demand - used


def peak_limited(system):
    """True when the array at the boosted peak delivers more AC power than the inverters can hand over."""
    return system.peak_dc_boost_kw * system.inverter_efficiency * (1 - system.ac_loss_pct / 100) > system.ac_kw


def used_fraction(window_h, months, energy, load_kw=None):
    """Share of the energy produced that a load takes inside a window centred on noon, with a sinusoidal day.

    The energy produced inside the window is capped, month by month, by what the load can take in it: its power
    times the hours of the window times the days of the month. Without a load power the cap does not apply.
    """
    used = 0.0
    for e, m in zip(energy, months):
        inside = e * min(1.0, math.sin(math.pi * min(window_h, m["N"]) / (2 * m["N"])))
        used += inside if load_kw is None else min(inside, load_kw * window_h * m["days"])
    return used / sum(energy)


@dataclass(frozen=True)
class Coverage:
    """Yearly demand at the supply and the largest share of it the production could cover."""
    demand_low_kwh: float
    demand_high_kwh: float
    low_pct: float
    high_pct: float


def coverage(demand, efficiency, energy_kwh):
    """Upper bound: it assumes the load takes every produced kilowatt hour."""
    low, high = (demand.hours_per_year * kw / efficiency
                 for kw in (demand.consumption_low_kw, demand.consumption_high_kw))
    return Coverage(low, high, min(1.0, energy_kwh / high) * 100, min(1.0, energy_kwh / low) * 100)


def run(parameters, system, load_kw=None):
    months = system.months
    fixed = fixed_losses(parameters, system)
    constant = math.prod(1 - value / 100 for _, value in fixed)
    profiles = system.profiles or (None,) * len(months)
    thermal = tuple(thermal_loss(m, system, parameters.thermal, profile) for m, profile in zip(months, profiles))
    pr = tuple((1 - t) * constant for t in thermal)
    reference = tuple(system.kwp * m["HT"] * m["days"] for m in months)
    before = tuple(r * p for r, p in zip(reference, pr))
    kept = 1 - system.clipping_pct / 100
    energy_months = tuple(e * kept for e in before)
    energy = sum(energy_months)
    ideal = system.kwp * system.poa_daily * 365
    sigma = math.sqrt(sum(v * v for v in parameters.uncertainty_pct.values()))
    degradation = parameters.degradation
    yearly = tuple(energy * (1 - (first_year_applied_pct(parameters) + degradation.annual_pct * (year - 1)) / 100)
                   for year in range(1, degradation.years + 1))

    def effective(peak):
        return min(system.ac_kw, peak * system.inverter_efficiency * (1 - system.ac_loss_pct / 100))

    thermal_yearly = 1 - sum(before) / sum(r * constant for r in reference)
    return Study(
        fixed, thermal, pr, energy_months, tuple(e / m["days"] for e, m in zip(energy_months, months)), sum(before),
        energy, sum(before) / ideal, energy / ideal, sum(m["HT"] * m["days"] for m in months),
        energy / system.kwp, thermal_yearly * 100, effective(system.peak_dc_kw), effective(system.peak_dc_boost_kw),
        sigma, {name: energy * (1 - z * sigma / 100) for name, z in parameters.exceedance}, yearly, sum(yearly),
        {w: used_fraction(w, months, energy_months, load_kw) for w in parameters.use.windows_h},
        energy / (system.ac_kw * HOURS_PER_YEAR) * 100,
        curtailment(system, energy, tuple(e / m["days"] for e, m in zip(energy_months, months)),
                    getattr(parameters.use, "daily_profile_kw", ())))
