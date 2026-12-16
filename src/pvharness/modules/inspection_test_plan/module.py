"""Plugin facade of the inspection and test plan."""
from dataclasses import asdict

from pvharness.contracts.envelope import Output
from pvharness.core.module import Module
from pvharness.modules.inspection_test_plan import parameters
from pvharness.modules.inspection_test_plan.presenter import Presenter


def counts(r):
    """How many units each activity is repeated on, from the design."""
    return dict(modules=int(r["layout.module_count"]), strings=len(r["dc.strings"]), inverters=int(r["inverter.units"]),
                system=1)


class InspectionTestPlanModule(Module):
    def parse(self, raw):
        return parameters.parse(raw)

    def compute(self, p, requirements):
        found = counts(requirements)
        return tuple((a, found[a.scope]) for a in p)

    def outputs(self, p, results):
        return [Output("itp.activities", [dict(asdict(a), units=n) for a, n in results], "-"),
                Output("itp.hold_points", sum(n for a, n in results if a.point == "H"), "-")]

    def markers(self, p, results):
        return Presenter(results).markers()

    def serialize(self, p, results):
        return dict(activities=[dict(asdict(a), units=n) for a, n in results])
