"""Plugin facade of the DC electrical design."""
from dataclasses import dataclass

from pvharness.contracts.envelope import Output
from pvharness.core.module import Module
from pvharness.modules.dc_design import context, domain, figures, parameters, record
from pvharness.modules.dc_design.presenter import Presenter


@dataclass(frozen=True)
class Results:
    context: context.Context
    study: domain.Study


class DcDesignModule(Module):
    def parse(self, raw):
        return parameters.parse(raw)

    def compute(self, p, requirements):
        gathered = context.build(requirements)
        return Results(gathered, domain.run(p, gathered.site))

    def outputs(self, p, results):
        study = results.study
        return [Output("dc.loss_pct", study.loss_pct, "%"),
                Output("dc.inverter_height", p.position.height_m, "m", "input"),
                Output("dc.section", study.section_mm2, "mm2"),
                Output("dc.voc_cold_max", max(s.voc_cold_v for s in study.strings), "V"),
                Output("dc.drop_max_pct", study.worst_drop[study.section_mm2], "%"),
                Output("dc.checks", dict(voltages_ok=study.voltages_ok, currents_ok=study.currents_ok,
                                         drop_ok=study.drop_ok, ampacity_ok=study.ampacity_ok,
                                         fuses_needed=study.fuses_needed), "-"),
                Output("dc.string_count", len(study.strings), "-")]

    def markers(self, p, results):
        return Presenter(p, results.context, results.study).markers()

    def serialize(self, p, results):
        return record.build(p, results.study)

    def figures(self, p, results, directory):
        return figures.draw(p, results.context, results.study, directory)

    def warnings(self, p, results):
        study = results.study
        checks = ((study.voltages_ok, "string voltages leave the admissible window."),
                  (study.currents_ok, "MPPT currents exceed the inverter limits."),
                  (study.drop_ok, "no cable section meets the voltage drop limit."),
                  (study.ampacity_ok, "cable ampacity is below the design current."),
                  (not study.fuses_needed, "string fuses are required."))
        return [message for passed, message in checks if not passed]
