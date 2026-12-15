"""Plugin facade of the DC electrical design."""
from dataclasses import dataclass, replace

from pvharness.contracts.envelope import Output
from pvharness.core import language
from pvharness.core.errors import ParameterError
from pvharness.core.module import Module
from pvharness.modules.electrical_design.dc import context, domain, figures, parameters, record
from pvharness.modules.electrical_design.dc.presenter import Presenter
from pvharness.knowledge import cable_tables
from pvharness.shared import inverter_position
from pvharness.shared.geometry import module_id

PLANES = {
    "es": "Hay superficies con distinto plano y los strings y entradas MPPT no se asignan por plano: debe verificarse "
          "el diseño (strings que unen superficies: {strings}).",
    "en": "Some surfaces have another plane and strings and MPPT inputs are not assigned by plane: the design must be "
          "verified (strings joining surfaces: {strings})."}


@dataclass(frozen=True)
class Results:
    context: context.Context
    study: domain.Study
    parameters: object = None  # with the inverter position resolved


def design_data(parameters, study, parameters_plan):
    """Which modules form every string and where the inverters stand."""
    strings = [dict(string=s.id, inverter=s.inverter, mppt=s.mppt, circuit_length_m=round(s.length_m, 3),
                    section_mm2=s.section_mm2,
                    modules=[module_id(n) for n in range(s.first, s.last + 1)]) for s in study.strings]
    position = dict(along_m=round(study.inverter_x_m, 3), height_m=parameters.position.height_m)
    return [Output("dc.strings", strings, "-"), Output("dc.inverter_position", position, "m"),
            Output("dc.string_plan", [list(i) for i in parameters_plan], "-")]


def positioned(p, requirements):
    """Parameters with the inverter position of the layout; the legacy value of the DC design only as a fallback."""
    if "layout.inverter_position" in requirements:
        return replace(p, position=inverter_position.read(requirements["layout.inverter_position"]))
    if p.position is None:
        raise ParameterError("electrical-design.dc: the inverter position is not declared: give `inverter_position` in the "
                             "array layout inputs")
    return p


class DcDesignModule(Module):
    def parse(self, raw):
        p = parameters.parse(raw)
        if p.cable.sun_exposed:  # the factor of the stored standard, so the study and the memo state the same one
            p = replace(p, cable=replace(p.cable, sun_factor=cable_tables.load_sun_factor()))
        return p

    def compute(self, p, requirements):
        gathered = context.build(requirements)
        gathered = replace(gathered, site=replace(gathered.site, cable_tables=cable_tables.load()))
        resolved = positioned(p, requirements)
        return Results(gathered, domain.run(resolved, gathered.site), resolved)

    def outputs(self, p, results):
        p, study = results.parameters, results.study
        return [Output("dc.loss_pct", study.loss_pct, "%"),
                Output("dc.inverter_height", p.position.height_m, "m", "input"),
                Output("dc.section", study.section_mm2, "mm2"),
                Output("dc.bonding_section", p.cable.bonding_section_mm2, "mm2", "input"),
                Output("dc.voc_cold_max", max(s.voc_cold_v for s in study.strings), "V"),
                Output("dc.drop_max_pct", study.drop_max_pct, "%"),
                Output("dc.checks", dict(voltages_ok=study.voltages_ok, currents_ok=study.currents_ok,
                                         drop_ok=study.drop_ok, ampacity_ok=study.ampacity_ok,
                                         fuses_needed=study.fuses_needed), "-"),
                Output("dc.string_count", len(study.strings), "-"),
                *([Output("dc.bypass", dict(boxes=study.bypass.boxes, fuses=study.bypass.fuses,
                                            extension_m=study.bypass.extension_m,
                                            switch_a=p.cable.bypass.switch_rating_a, fuse_a=p.cable.bypass.fuse_rating_a,
                                            loss_pct=study.bypass.loss_pct), "-")] if study.bypass else []),
                *design_data(p, study, study.plan)]

    def markers(self, p, results):
        return Presenter(results.parameters, results.context, results.study).markers()

    def serialize(self, p, results):
        return record.build(results.parameters, results.study)

    def figures(self, p, results, directory):
        return figures.draw(results.parameters, results.context, results.study, directory)

    def blockers(self, p, results):
        if not results.context.own_planes:
            return []
        mixed = domain.spanning(results.context.site, results.study.strings)
        return [PLANES[language.current()].format(strings=", ".join(mixed) if mixed else "-")]

    def warnings(self, p, results):
        study = results.study
        checks = ((study.voltages_ok, "string voltages leave the admissible window."),
                  (study.currents_ok, "MPPT currents exceed the inverter limits."),
                  (study.drop_ok, "no cable section meets the voltage drop limit."),
                  (study.ampacity_ok, "cable ampacity is below the design current."),
                  (not study.fuses_needed, "string fuses are required."))
        if study.bypass is not None:
            checks += ((study.bypass.switch_ok, "bypass switch rating is below the design current."),
                       (study.bypass.fuse_ok, "bypass fuse rating is outside design current and module series fuse."),
                       (study.bypass.outage_ok, "a string with one group out leaves the MPPT window."))
        found = [message for passed, message in checks if not passed]
        mixed = domain.spanning(results.context.site, study.strings)
        if mixed:
            found.append(f"strings {', '.join(mixed)} join modules of different areas.")
        return found
