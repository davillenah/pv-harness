"""Plugin facade of the decommissioning plan."""
from dataclasses import asdict

from pvharness.contracts.envelope import Output
from pvharness.core.module import Module
from pvharness.modules.decommissioning_plan import domain, parameters
from pvharness.modules.decommissioning_plan.presenter import Presenter, words


class DecommissioningPlanModule(Module):
    def parse(self, raw):
        return parameters.parse(raw)

    def compute(self, p, r):
        return domain.run(p, int(r["layout.module_count"]), r["pv_module.datasheet"], r["inverter.unit"],
                          int(r["inverter.units"]), r["bom.cables"])

    def outputs(self, p, plan):
        return [Output("decommissioning.mass_kg", dict(total=plan.mass_kg, complete=plan.complete), "kg"),
                Output("decommissioning.recovered_kg", plan.recovered_kg, "kg")]

    def markers(self, p, plan):
        return Presenter(p, plan).markers()

    def serialize(self, p, plan):
        return dict(lines=[asdict(l) for l in plan.lines], mass_kg=plan.mass_kg, recovered_kg=plan.recovered_kg,
                    unknown_sections=list(plan.unknown_sections))

    def warnings(self, p, plan):
        if not plan.unknown_sections:
            return []
        return [words()["unknown_cables"].format(sections=", ".join(plan.unknown_sections))]
