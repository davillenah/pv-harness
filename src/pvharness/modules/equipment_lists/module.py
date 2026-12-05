"""Plugin facade of the equipment and cable lists."""
from dataclasses import asdict, dataclass

from pvharness.contracts.envelope import Output
from pvharness.core.module import Module
from pvharness.modules.equipment_lists import context, domain, export, parameters
from pvharness.modules.equipment_lists.presenter import Presenter


@dataclass(frozen=True)
class Results:
    design: context.Design
    study: domain.Study


class EquipmentListsModule(Module):
    def parse(self, raw):
        return parameters.parse(raw)

    def compute(self, p, requirements):
        design = context.build(requirements)
        return Results(design, domain.run(p, design))

    def outputs(self, p, results):
        study = results.study
        return [Output("bom.materials", [asdict(m) for m in study.materials], "-"),
                Output("bom.cables", [asdict(c) for c in study.cables], "m"),
                Output("bom.pending_count", study.pending, "-")]

    def markers(self, p, results):
        return Presenter(p, results.design, results.study).markers()

    def serialize(self, p, results):
        study = results.study
        return dict(materials=[asdict(m) for m in study.materials], cables=[asdict(c) for c in study.cables],
                    dc_total_m=study.dc_total_m, ac_total_m=study.ac_total_m)

    def figures(self, p, results, directory):
        """Not drawings: the same lists as CSV files."""
        return export.write(Presenter(p, results.design, results.study), directory)

    def blockers(self, p, results):
        pending = results.study.pending
        return [p.text["blocker"].format(count=pending)] if pending else []

    def warnings(self, p, results):
        count = results.study.pending
        return [f"{count} items of the lists are still to be defined."] if count else []
