"""Plugin facade of the consolidated technical report."""
from dataclasses import dataclass

from pvharness.contracts.envelope import Output
from pvharness.core.module import Module
from pvharness.modules.consolidated_report import domain, facts, figures, parameters
from pvharness.modules.consolidated_report.presenter import Presenter


@dataclass(frozen=True)
class Results:
    requirements: dict
    facts: dict
    study: domain.Study


def gather(r):
    return domain.Evidence(r["dc.checks"], r["ac.feeder"], r["wind.module_capacity_ok"], r["pv_module.checks"],
                           r.get("economics.evaluated", False))


class ConsolidatedReportModule(Module):
    def parse(self, raw):
        return parameters.parse(raw)

    def compute(self, p, requirements):
        return Results(dict(requirements), facts.build(requirements, p.text), domain.run(p, gather(requirements)))

    def outputs(self, p, results):
        return [Output("report.pending_items", [i.text.format(**results.facts) for i in results.study.pending], "-"),
                Output("report.electrical_ok", results.study.electrical_ok, "-")]

    def markers(self, p, results):
        return Presenter(p, results.facts, results.study).markers()

    def serialize(self, p, results):
        return dict(facts=results.facts, electrical_ok=results.study.electrical_ok,
                    pending=[i.text.format(**results.facts) for i in results.study.pending])

    def figures(self, p, results, directory):
        return figures.draw(p, results.requirements, results.facts, directory)

    def blockers(self, p, results):
        return [i.text.format(**results.facts) for i in results.study.pending]

    def warnings(self, p, results):
        return [f"{len(results.study.pending)} items are still open before construction."]
