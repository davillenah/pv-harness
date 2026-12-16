"""Plugin facade of the economic evaluation (internal memo)."""
from dataclasses import dataclass

from pvharness.contracts.envelope import Output
from pvharness.core import language
from pvharness.core.module import Module
from pvharness.modules.economic_evaluation import domain, parameters, record
from pvharness.modules.economic_evaluation.presenter import Presenter


NAMES = {"es": dict(capex="costo de inversión", opex_annual="costo anual de operación y mantenimiento",
                    tariff="tarifa", discount_rate="tasa de descuento"),
         "en": dict(capex="investment cost", opex_annual="annual operation and maintenance cost", tariff="tariff",
                    discount_rate="discount rate")}
UNDEFINED = {"es": "VAN, TIR, período de repago y LCOE quedan «A definir» porque faltan: {missing}.",
             "en": "NPV, IRR, payback and LCOE are left undefined because these are missing: {missing}."}


@dataclass(frozen=True)
class Results:
    plant: domain.Plant
    study: domain.Study


def gather(r):
    degradation = r["production.degradation"]
    return domain.Plant(r["layout.dc_power"], r["production.annual"], degradation.get("first_year_applied_pct", degradation["first_year_pct"]),
                        degradation["annual_pct"], degradation["years"],
                        r.get("energy.curtailed", {}).get("kwh"))


class EconomicEvaluationModule(Module):
    def parse(self, raw):
        return parameters.parse(raw)

    def compute(self, p, requirements):
        plant = gather(requirements)
        return Results(plant, domain.run(p, plant))

    def outputs(self, p, results):
        indicators = results.study.indicators
        data = {}
        if indicators is not None:
            data = dict(npv=indicators.npv, irr=indicators.irr, payback_years=indicators.payback_years,
                        lcoe=indicators.lcoe)
        money = dict(capex=p.capex, opex_annual=p.opex_annual, tariff=p.tariff, discount_rate=p.discount_rate,
                     tariff_escalation=p.tariff_escalation)
        return [Output("economics.evaluated", indicators is not None, "-"),
                Output("economics.indicators", data, "-"),
                Output("economics.money", money, "-")]

    def markers(self, p, results):
        return Presenter(p, results.plant, results.study).markers()

    def serialize(self, p, results):
        return record.build(results.plant, results.study)

    def figures(self, p, results, directory):
        return []

    def warnings(self, p, results):
        if p.missing:
            return [f"economic data missing ({', '.join(p.missing)}); indicators are not evaluated."]
        return []

    def blockers(self, p, results):
        if not p.missing:
            return []
        names = NAMES[language.current()]
        return [UNDEFINED[language.current()].format(missing=", ".join(names[name] for name in p.missing))]
