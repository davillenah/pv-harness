"""Plugin facade of the consolidated technical report."""
from dataclasses import dataclass

from pvharness.contracts.envelope import Output
from pvharness.core.module import Module
from pvharness.modules.consolidated_report import domain, facts, figures, matters, parameters
from pvharness.modules.consolidated_report.presenter import Presenter


@dataclass(frozen=True)
class Results:
    requirements: dict
    facts: dict
    study: domain.Study


def _extra(results):
    return matters.capacity(results.facts) + matters.unstudied(results.requirements)


def gather(r):
    # without a wind study the module against wind is not verified: the item stays open
    return domain.Evidence(r["dc.checks"], r["ac.feeder"], r.get("wind.module_capacity_ok", False), r["pv_module.checks"],
                           r.get("economics.evaluated", False))


class ConsolidatedReportModule(Module):
    def parse(self, raw):
        return parameters.parse(raw)

    def compute(self, p, requirements):
        return Results(dict(requirements), facts.build(requirements, p.text), domain.run(p, gather(requirements)))

    @staticmethod
    def _pending(results):
        return [i.text.format(**results.facts) for i in results.study.pending] + list(_extra(results))

    def outputs(self, p, results):
        return [Output("report.pending_items", self._pending(results), "-"),
                Output("report.electrical_ok", results.study.electrical_ok, "-")]

    def markers(self, p, results):
        return Presenter(p, results.facts, results.study, _extra(results)).markers()

    def serialize(self, p, results):
        return dict(facts=results.facts, electrical_ok=results.study.electrical_ok,
                    pending=self._pending(results))

    def figures(self, p, results, directory):
        return figures.draw(p, results.requirements, results.facts, directory)

    def blockers(self, p, results):
        return self._pending(results)

    def warnings(self, p, results):
        return [f"{len(self._pending(results))} items are still open before construction."]
