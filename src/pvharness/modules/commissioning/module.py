"""Plugin facade of the commissioning protocol."""
from dataclasses import asdict, dataclass

from pvharness.contracts.envelope import Output
from pvharness.core.module import Module
from pvharness.modules.commissioning import domain, parameters
from pvharness.modules.commissioning.presenter import Presenter


@dataclass(frozen=True)
class Results:
    requirements: dict
    study: domain.Study


class CommissioningModule(Module):
    def parse(self, raw):
        return parameters.parse(raw)

    def compute(self, p, requirements):
        return Results(requirements, domain.run(p, requirements["pv_module.datasheet"],
                                                          requirements["dc.strings"], requirements["dc.voc_cold_max"]))

    def outputs(self, p, results):
        study, row = results.study, results.study.insulation
        return [Output("commissioning.strings", [asdict(s) for s in study.strings], "-"),
                Output("commissioning.insulation",
                       dict(system_voltage_v=study.system_voltage_v, row=asdict(row) if row else None), "-")]

    def markers(self, p, results):
        return Presenter(p, results).markers()

    def serialize(self, p, results):
        study = results.study
        return dict(strings=[asdict(s) for s in study.strings], system_voltage_v=study.system_voltage_v,
                    insulation=asdict(study.insulation) if study.insulation else None)

    def blockers(self, p, results):
        study = results.study
        if study.insulation is None:
            return [Presenter.words()["no_row"].format(voltage=round(study.system_voltage_v))]
        return []
