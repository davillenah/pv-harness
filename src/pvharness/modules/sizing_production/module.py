"""Plugin facade of the final sizing and energy production."""
from dataclasses import dataclass

from pvharness.contracts.envelope import Output
from pvharness.core import language
from pvharness.core.errors import ParameterError
from pvharness.core.module import Module
from pvharness.modules.sizing_production import domain, figures, parameters, record
from pvharness.modules.sizing_production.presenter import Presenter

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


def gather(r):
    unknown = r.get("shading.obstacle_basis") == "not-evaluated"  # then no loss row is shown
    sheet, clipping = r["pv_module.datasheet"], r["inverter.clipping"]
    system = domain.System(
        tuple(r["solar.monthly"]), r["solar.poa_daily"], r["layout.module_count"] * sheet["pmax_w"] / 1000,
        sheet["g_pmax_pct"], sheet["nmot_c"], None if unknown else r["shading.obstacle_loss"], r["shading.incidence_loss"],
        r["dc.loss_pct"], r["ac.loss_pct"], r["inverter.efficiency"], r["inverter.ac_power"], clipping["nominal_pct"],
        clipping["boosted_pct"], clipping["peak_dc_kw"], clipping["peak_dc_boost_kw"], r.get("shading.rows_loss"), r.get("planes.loss"))
    return Context(system, dict(r))


class SizingProductionModule(Module):
    def parse(self, raw):
        return parameters.parse(raw)

    def compute(self, p, requirements):
        context = gather(requirements)
        for key, value in (("rows", context.system.rows_loss_pct), ("planes", context.system.planes_loss_pct)):
            if value is not None and key not in p.text["loss_labels"]:
                raise ParameterError(f"sizing-production.output_text.loss_labels.{key}: required for this study")
        return Results(context, domain.run(p, context.system))

    def outputs(self, p, results):
        study, system = results.study, results.context.system
        losses = dict(fixed=[[key, value] for key, value in study.fixed_losses], thermal_pct=study.thermal_yearly_pct,
                      clipping_pct=system.clipping_pct)
        return [Output("production.annual", study.energy, "kWh/year"),
                Output("production.p90", study.exceedance["P90"], "kWh/year"),
                Output("production.performance_ratio", study.pr, "-"),
                Output("production.specific_yield", study.specific_yield, "kWh/kWp.year"),
                Output("production.effective_ac", study.effective_ac_kw, "kW"),
                Output("production.monthly", list(study.energy_months), "kWh"),
                Output("production.exceedance", study.exceedance, "kWh/year"),
                Output("production.accumulated", study.accumulated, "kWh"),
                Output("production.degradation", dict(first_year_pct=p.degradation.first_year_pct,
                                                      annual_pct=p.degradation.annual_pct,
                                                      years=p.degradation.years,
                                                      last_year_kwh=study.yearly[-1]), "%"),
                Output("production.losses", losses, "%"),
                Output("production.self_use", {f"{w:g}": v for w, v in study.self_use.items()}, "-")]

    def markers(self, p, results):
        return Presenter(p, results.context, results.study).markers()

    def serialize(self, p, results):
        return record.build(p, results.context.system, results.study)

    def figures(self, p, results, directory):
        return figures.draw(p, results.context, results.study, directory)

    def blockers(self, p, results):
        return [] if p.variability_source else [MESSAGES[language.current()]]

    def warnings(self, p, results):
        messages = ["the use profile of the main load is unknown; self-use is shown as scenarios."]
        if results.context.system.clipping_boost_pct > 1:
            messages.append("clipping under cloud-enhanced irradiance exceeds 1 %.")
        return messages
