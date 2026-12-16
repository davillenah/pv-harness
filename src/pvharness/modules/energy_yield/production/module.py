"""Plugin facade of the final sizing and energy production."""
from dataclasses import dataclass, replace

from pvharness.contracts.envelope import Output
from pvharness.core import language
from pvharness.core.errors import ParameterError
from pvharness.core.module import Module
from pvharness.modules.energy_yield.production import domain, figures, parameters, record, wording
from pvharness.modules.energy_yield.production.presenter import Presenter
from pvharness.shared import bifacial, hourly

MESSAGES = {
    "es": "La variabilidad interanual de la irradiancia no tiene fuente declarada: el P90 no debe usarse sin justificarla.",
    "en": "The yearly irradiance variability has no declared source: P90 must not be relied on until it is justified."}


@dataclass(frozen=True)
class Context:
    system: domain.System
    requirements: dict


@dataclass(frozen=True)
class Results:
    context: Context
    study: domain.Study


def _irradiation(r):
    """Monthly and yearly irradiation of the field: surfaces with other planes move it, month by month."""
    months, daily = tuple(r["solar.monthly"]), r["solar.poa_daily"]
    ratios = r.get("planes.monthly_ratio")
    if ratios is None:
        return months, daily
    return (tuple(dict(m, HT=m["HT"] * k) for m, k in zip(months, ratios)),
            daily * (1 - r["planes.loss"] / 100))


def _export(r):
    """Export limit in kW and the share of the output it cuts, when the inverter study applied a declared limit."""
    found = r.get("inverter.export_curtailment")
    return (None, None) if found is None else (found["limit_kw"], found["curtailed_pct"])


def _load_kw(r):
    """Power of the main load in kW, or None when the project defines none."""
    return r["load.profile"]["power_kw"] if "load.profile" in r else None


def _profiles(r, months):
    """Hourly irradiance of the mean day of each month on the plane of the field, scaled to the monthly irradiation."""
    plane = hourly.Plane(r["site.latitude"], r["array.tilt"], r["array.azimuth"], r["array.albedo"])
    found = []
    for month in months:
        day = hourly.mean_day(month, plane)
        found.append(day.irradiance * 1000 * month["HT"] / (float(day.irradiance.sum()) * day.step_h))
    return tuple(found)


def bifacial_gain(p, r, months):
    """Rear-face gain in % of the front energy, or None when the module is not declared bifacial with its data."""
    if p.bifacial is None:
        return None
    weights = [m["days"] for m in months]
    ghi, diffuse, front = (sum(m[key] * d for m, d in zip(months, weights)) for key in ("H", "Hd", "HT"))
    coverage = bifacial.ground_coverage(r.get("layout.rows"), r.get("layout.row_pitch"),
                                        r.get("layout.projected_width") or 0, r["array.tilt"])
    rear = bifacial.rear_irradiation(ghi, diffuse, r["array.albedo"], r["array.tilt"], coverage)
    b = p.bifacial
    return bifacial.gain_pct(rear, front, b.bifaciality_pct, b.rear_shading_pct, b.rear_mismatch_pct)


def gather(r):
    # a loss that no study evaluated gets no row: the report says so and stays open
    unknown = r.get("shading.obstacle_basis") == "not-evaluated" or "shading.obstacle_loss" not in r
    months, daily = _irradiation(r)
    sheet, clipping = r["pv_module.datasheet"], r["inverter.clipping"]
    system = domain.System(
        months, daily, r["inverter.modules"] * sheet["pmax_w"] / 1000, sheet["g_pmax_pct"], sheet["nmot_c"],
        None if unknown else r.get("shading.obstacle_loss"), r["shading.incidence_loss"], r["dc.loss_pct"],
        r["ac.loss_pct"], r["inverter.efficiency"], r["inverter.ac_power"], clipping["nominal_pct"],
        clipping["boosted_pct"], clipping["peak_condition_dc_kw"],
        clipping["peak_condition_boost_dc_kw"], r.get("rows.loss"),
        *_export(r), _profiles(r, months))
    return Context(system, dict(r))


_words = wording.words


def unstudied(r):
    """What the production figures leave out or take from the reference plane."""
    words = _words()
    cases = (("obstacles", r.get("shading.obstacle_basis") == "not-evaluated" or "shading.obstacle_loss" not in r),
             ("rows", r.get("rows.basis") == "not-evaluated"),
             ("planes", "planes.monthly_ratio" in r))
    return [words[key] for key, applies in cases if applies]


def mean_day(p, results):
    """Mean PV power of every hour of the mean day of each month, with the declared 24 h load when there is one."""
    months, study = results.context.system.months, results.study
    pv = [[day * share for share in domain.hourly_share(m["N"])] for m, day in zip(months, study.energy_day)]
    load = list(p.use.daily_profile_kw) or None
    return dict(days=[m["days"] for m in months], pv_kw=pv, load_kw=load)


class SizingProductionModule(Module):
    def parse(self, raw):
        return parameters.parse(raw)

    def compute(self, p, requirements):
        context = gather(requirements)
        gain = bifacial_gain(p, requirements, context.system.months)
        if gain is not None:
            context = Context(replace(context.system, bifacial_gain_pct=gain), context.requirements)
        if context.system.rows_loss_pct is not None and "rows" not in p.text["loss_labels"]:
            raise ParameterError("energy-yield.production.output_text.loss_labels.rows: required when rows shade each other")
        for where, labels in (("loss_labels", p.text["loss_labels"]), ("figure.short", p.text["figure"]["short"])):
            missing = [key for key, _ in domain.fixed_losses(p, context.system) if key not in labels]
            if missing:
                raise ParameterError(f"energy-yield.production.output_text.{where}.{missing[0]}: required for a declared loss")
        return Results(context, domain.run(p, context.system, _load_kw(requirements)))

    def outputs(self, p, results):
        study, system = results.study, results.context.system
        losses = dict(fixed=[[key, value] for key, value in study.fixed_losses], thermal_pct=study.thermal_yearly_pct,
                      clipping_pct=system.clipping_pct)
        found = [Output("production.annual", study.energy, "kWh/year"),
                Output("production.p90", study.exceedance["P90"], "kWh/year"),
                Output("production.performance_ratio", study.pr, "-"),
                Output("production.specific_yield", study.specific_yield, "kWh/kWp.year"),
                Output("production.effective_ac", study.effective_ac_kw, "kW"),
                Output("production.monthly", list(study.energy_months), "kWh"),
                Output("production.exceedance", study.exceedance, "kWh/year"),
                Output("production.accumulated", study.accumulated, "kWh"),
                Output("production.degradation", dict(first_year_pct=p.degradation.first_year_pct,
                                                      first_year_applied_pct=domain.first_year_applied_pct(p),
                                                      annual_pct=p.degradation.annual_pct,
                                                      years=p.degradation.years,
                                                      last_year_kwh=study.yearly[-1]), "%"),
                Output("production.losses", losses, "%")]
        if study.curtailment is not None:
            found.append(Output("energy.curtailed", dict(
                kwh=study.curtailment.curtailed_kwh, pct=study.curtailment.curtailed_pct,
                limit_kw=study.curtailment.limit_kw, with_limit_kwh=study.curtailment.with_kwh,
                without_limit_kwh=study.curtailment.without_kwh), "kWh/year"))
        found.append(Output("production.mean_day", mean_day(p, results), "kW"))
        if p.emissions is not None:  # the grid factor the energy displaces, for the carbon footprint
            found.append(Output("emissions.grid_factor", dict(kg_kwh=p.emissions.factor_kg_kwh, source=p.emissions.source,
                                                             year=p.emissions.year), "kg/kWh"))
        if "load.profile" in results.context.requirements:  # self-use is the share of the production a load takes
            found.append(Output("production.self_use", {f"{w:g}": v for w, v in study.self_use.items()}, "-"))
        return found

    def markers(self, p, results):
        found = Presenter(p, results.context, results.study).markers()
        notes = unstudied(results.context.requirements)
        if notes:
            found["TABLE_LOSSES"] += "\n\n" + "\n\n".join(f"> {note}" for note in notes)
        return found

    def serialize(self, p, results):
        return record.build(p, results.context.system, results.study)

    def figures(self, p, results, directory):
        return figures.draw(p, results.context, results.study, directory)

    def blockers(self, p, results):
        found = [] if p.variability_source else [MESSAGES[language.current()]]
        return found + unstudied(results.context.requirements)

    def warnings(self, p, results):
        messages = ["the use profile of the main load is unknown; self-use is shown as scenarios."]
        if results.context.system.clipping_boost_pct > 1:
            messages.append("clipping under cloud-enhanced irradiance exceeds 1 %.")
        return messages
