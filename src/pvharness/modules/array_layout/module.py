"""Plugin facade of the array layout."""
from dataclasses import dataclass

from pvharness.contracts.envelope import Output
from pvharness.core.errors import ParameterError
from pvharness.core.formatting import number
from pvharness.core.module import Module
from pvharness.modules.array_layout import context, domain, figures, parameters, plan, record
from pvharness.modules.array_layout.presenter import Presenter
from pvharness.shared import hourly
from pvharness.shared.geometry import SpacedLayout
from pvharness.shared.orientation import Landscape, Portrait
from pvharness.shared.row_shading import annual_loss_pct


@dataclass(frozen=True)
class Results:
    context: context.Context
    study: domain.Study
    plan: plan.Plan


def row_loss_pct(results):
    """Direct irradiation lost between spaced rows of the reference surface, or None when rows are coplanar."""
    context, chosen = results.context, results.study.chosen
    if not isinstance(chosen.layout, SpacedLayout) or not context.months:
        return None
    plane = hourly.Plane(context.latitude, context.tilt, context.azimuth, context.albedo)
    slope = Portrait().sides(context.module)[1] if chosen.orientation == Portrait.name \
        else Landscape().sides(context.module)[1]
    return annual_loss_pct(context.months, plane, slope, chosen.layout.row_step_m, chosen.layout.rows)


def design_data(results):
    """Where every module stands, for the studies that follow and for the harnesses that draw or model it."""
    adopted = results.plan
    frame = dict(origin="start of the reference structure, on its axis", east="x", north="y",
                 row_bearing_deg=adopted.row_bearing_deg, user_defined=adopted.user_defined)
    areas = [dict(id=z.id, name=z.name, mode=z.mode, orientation=z.orientation, modules=z.count,
                  kwp=round(z.kwp, 3), excluded=z.excluded,
                  **({} if z.tilt_deg is None else dict(tilt_deg=z.tilt_deg, azimuth_deg=z.azimuth_deg)),
                  **({} if z.row_bearing_deg is None else dict(spaced=True, row_bearing_deg=z.row_bearing_deg)))
             for z in adopted.zones]
    return [Output("layout.frame", frame, "-"), Output("layout.areas", areas, "-"),
            Output("layout.placements", list(adopted.placements), "m")]


class ArrayLayoutModule(Module):
    def parse(self, raw):
        return parameters.parse(raw)

    def compute(self, p, requirements):
        c = context.build(requirements)
        study = domain.compare(c.module, p.reference_module, c.geometry, c.tilt, c.configuration)
        if c.geometry.spacing and "row_shading" not in p.text["areas"]:
            raise ParameterError("array-layout.output_text.areas.row_shading: required when rows are spaced")
        return Results(c, study, plan.build(p.areas, c, study, p.text["areas"]["structure"]))

    def outputs(self, p, results):
        study, chosen = results.study, results.study.chosen
        result, adopted = chosen.layout, results.plan
        return [Output("layout.option", study.adopted, "-"),
                Output("layout.module_count", adopted.count, "-"),
                Output("layout.dc_power", adopted.kwp, "kWp"),
                Output("layout.pitch", chosen.pitch_m, "m"),
                Output("layout.occupied_length", result.occupied_length_m, "m"),
                Output("layout.projected_width", result.projected_width_m, "m"),
                Output("layout.overhang_per_side", result.overhang_m, "m"),
                Output("layout.high_edge_rise", study.high_edge_rise_m, "m"),
                Output("layout.module_area", adopted.module_area_m2, "m2"),
                *design_data(results)]

    def markers(self, p, results):
        return Presenter(p, results.context, results.study, results.plan).markers()

    def serialize(self, p, results):
        return record.build(p, results.context, results.study, results.plan)

    def figures(self, p, results, directory):
        return figures.draw(p, results.context, results.study, directory, results.plan)

    def blockers(self, p, results):
        others = [z.name for z in results.plan.zones if z.tilt_deg is not None]
        matters = [p.text["areas"]["other_planes"].format(areas=", ".join(others))] if others else []
        loss = row_loss_pct(results)
        if loss is not None:
            matters.append(p.text["areas"]["row_shading"].format(loss=number(loss)))
        return matters

    def warnings(self, p, results):
        if not results.plan.user_defined:
            return []
        return ["user-defined areas: row shading, wind zones and quantities by structure length still describe "
                "the reference structure."]
