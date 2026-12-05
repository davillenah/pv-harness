"""Plugin facade of the array layout."""
from dataclasses import dataclass

from pvharness.contracts.envelope import Output
from pvharness.core.module import Module
from pvharness.modules.array_layout import context, domain, figures, parameters, record
from pvharness.modules.array_layout.presenter import Presenter
from pvharness.shared.geometry import placements


@dataclass(frozen=True)
class Results:
    context: context.Context
    study: domain.Study


def design_data(results):
    """Where every module stands, for the harnesses that draw or model the installation."""
    bearing = (results.context.azimuth + 90) % 360
    frame = dict(origin="start of the structure, on its axis", east="x", north="y", row_bearing_deg=bearing)
    return [Output("layout.frame", frame, "-"),
            Output("layout.placements", placements(results.study.chosen.layout, results.context.geometry, bearing),
                   "m")]


class ArrayLayoutModule(Module):
    def parse(self, raw):
        return parameters.parse(raw)

    def compute(self, p, requirements):
        c = context.build(requirements)
        study = domain.compare(c.module, p.reference_module, c.geometry, c.tilt, c.configuration)
        return Results(c, study)

    def outputs(self, p, results):
        study, chosen = results.study, results.study.chosen
        result = chosen.layout
        return [Output("layout.option", study.adopted, "-"),
                Output("layout.module_count", result.count, "-"),
                Output("layout.dc_power", result.kwp, "kWp"),
                Output("layout.pitch", chosen.pitch_m, "m"),
                Output("layout.occupied_length", result.occupied_length_m, "m"),
                Output("layout.projected_width", result.projected_width_m, "m"),
                Output("layout.overhang_per_side", result.overhang_m, "m"),
                Output("layout.high_edge_rise", study.high_edge_rise_m, "m"),
                Output("layout.module_area", chosen.module_area_m2, "m2"),
                *design_data(results)]

    def markers(self, p, results):
        return Presenter(p, results.context, results.study).markers()

    def serialize(self, p, results):
        return record.build(p, results.context, results.study)

    def figures(self, p, results, directory):
        return figures.draw(p, results.context, results.study, directory)
