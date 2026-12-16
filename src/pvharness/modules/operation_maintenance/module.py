"""Plugin facade of the operation and maintenance manual."""
from dataclasses import asdict, dataclass

from pvharness.contracts.envelope import Output
from pvharness.core.module import Module
from pvharness.modules.operation_maintenance import domain, parameters
from pvharness.modules.operation_maintenance.presenter import Presenter


@dataclass(frozen=True)
class Results:
    requirements: dict
    counts: dict
    study: domain.Study


def counts(r):
    """How many units each task or spare applies to, from the design."""
    return dict(modules=int(r["layout.module_count"]), strings=len(r["dc.strings"]),
                inverters=int(r["inverter.units"]), system=1)


class OperationMaintenanceModule(Module):
    def parse(self, raw):
        return parameters.parse(raw)

    def compute(self, p, requirements):
        found = counts(requirements)
        return Results(requirements, found, domain.run(p, found))

    def outputs(self, p, results):
        study = results.study
        return [Output("maintenance.plan", [asdict(t) for t in study.tasks], "-"),
                Output("maintenance.annual_hours", study.annual_hours, "h"),
                Output("maintenance.spares", [asdict(s) for s in study.spares], "-")]

    def markers(self, p, results):
        return Presenter(results).markers()

    def serialize(self, p, results):
        study = results.study
        return dict(counts=results.counts, tasks=[asdict(t) for t in study.tasks],
                    spares=[asdict(s) for s in study.spares], annual_hours=study.annual_hours)
