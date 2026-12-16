"""Plugin facade of the lender model."""
from dataclasses import dataclass

from pvharness.contracts.envelope import Output
from pvharness.core.module import Module
from pvharness.modules.lender_model import domain, parameters
from pvharness.modules.lender_model.presenter import Presenter, words

NEEDED = ("capex", "opex_annual", "tariff")


@dataclass(frozen=True)
class Results:
    money: dict
    study: object  # None while the economic data are missing


def missing(money):
    return [key for key in NEEDED if money.get(key) is None]


class LenderModelModule(Module):
    def parse(self, raw):
        return parameters.parse(raw)

    def compute(self, p, requirements):
        money = requirements["economics.money"]
        if missing(money):
            return Results(money, None)
        degradation = requirements["production.degradation"]
        first = degradation.get("first_year_applied_pct", degradation["first_year_pct"])
        terms = domain.Money(float(money["capex"]), float(money["opex_annual"]), float(money["tariff"]),
                             float(money.get("tariff_escalation") or 0.0))
        return Results(money, domain.run(p, terms, float(requirements["production.annual"]),
                                         float(requirements["production.p90"]), first, degradation["annual_pct"]))

    def outputs(self, p, results):
        s = results.study
        debt = dict(evaluated=False) if s is None else dict(evaluated=True, amount=s.debt, gearing=s.gearing)
        ratios = {} if s is None else dict(p50=s.min_dscr("p50"), p90=s.min_dscr("p90"))
        return [Output("lender.debt", debt, "currency"), Output("lender.min_dscr", ratios, "-")]

    def markers(self, p, results):
        return Presenter(p, results).markers()

    def serialize(self, p, results):
        s = results.study
        if s is None:
            return dict(evaluated=False, missing=missing(results.money))
        return dict(evaluated=True, debt=s.debt, capacity=s.capacity, gearing=s.gearing, p90_ratio=s.p90_ratio,
                    min_dscr_p50=s.min_dscr("p50"), min_dscr_p90=s.min_dscr("p90"),
                    service=[y.service for y in s.years])

    def blockers(self, p, results):
        if results.study is not None:
            return []
        return [words()["pending"].format(missing=", ".join(words()["names"][k] for k in missing(results.money)))]
