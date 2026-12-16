"""Plugin facade of the capacity test and monitoring."""
from dataclasses import asdict, dataclass

from pvharness.contracts.envelope import Output
from pvharness.core.module import Module
from pvharness.modules.capacity_test import domain, parameters
from pvharness.modules.capacity_test.presenter import Presenter


@dataclass(frozen=True)
class Results:
    design: dict
    study: domain.Study


def design(r):
    """The values of the design the test is measured against."""
    sheet, conditions = r["pv_module.datasheet"], r["design.conditions"]
    return dict(kwp=float(r["inverter.dc_power"]), ac_kw=float(r["inverter.ac_power"]),
                efficiency=float(r["inverter.efficiency"]), g_pmax_pct=float(sheet["g_pmax_pct"]),
                nmot_c=float(sheet["nmot_c"]), nmot_ambient_c=float(conditions["nmot_ambient_c"]),
                nmot_irradiance=float(conditions["nmot_irradiance_w_m2"]), dc_loss_pct=float(r["dc.loss_pct"]),
                ac_loss_pct=float(r["ac.loss_pct"]))


class CapacityTestModule(Module):
    def parse(self, raw):
        return parameters.parse(raw)

    def compute(self, p, requirements):
        found = design(requirements)
        return Results(found, domain.run(p, found))

    def outputs(self, p, results):
        study = results.study
        return [Output("capacity.expected_kw", study.expected_kw, "kW"),
                Output("monitoring.sensors", [asdict(s) for s in study.sensors], "-")]

    def markers(self, p, results):
        return Presenter(p, results).markers()

    def serialize(self, p, results):
        return dict(design=results.design, study=asdict(results.study))
