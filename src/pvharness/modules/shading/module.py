"""Plugin facade of the shading study."""
from dataclasses import dataclass

from pvharness.contracts.envelope import Output
from pvharness.core.module import Module
from pvharness.modules.shading import domain, figures, parameters, record
from pvharness.modules.shading.presenter import Presenter


@dataclass(frozen=True)
class Inputs:
    site: domain.Site
    configuration: str
    length_m: float
    width_m: float
    rise_m: float

    @property
    def chord_m(self):
        return self.length_m if self.configuration == "Portrait" else self.width_m


@dataclass(frozen=True)
class Results:
    inputs: Inputs
    study: domain.Study


def _placed(r):
    """Real positions replace the even spacing only where the user defined the areas."""
    if not r.get("layout.frame", {}).get("user_defined"):
        return ()
    return tuple((p["east_m"], p["north_m"]) for p in r["layout.placements"])


def gather(r):
    site = domain.Site(r["site.latitude"], r["array.tilt"], r["array.azimuth"], r["array.albedo"],
                       tuple(r["solar.monthly"]), r["layout.module_count"], r["layout.occupied_length"],
                       r["structure.geometry"]["length_m"], _placed(r))
    return Inputs(site, r["layout.configuration"], r["pv_module.length"], r["pv_module.width"],
                  r["layout.high_edge_rise"])


class ShadingModule(Module):
    def parse(self, raw):
        return parameters.parse(raw)

    def compute(self, p, requirements):
        inputs = gather(requirements)
        return Results(inputs, domain.run(p, inputs.site))

    def outputs(self, p, results):
        study = results.study
        low, high = (study.heights[h] for h in p.estimated_heights_m)
        return [Output("shading.incidence_loss", study.incidence_pct, "%"),
                Output("shading.obstacle_loss_min", low.loss_pct, "%"),
                Output("shading.obstacle_loss_max", high.loss_pct, "%"),
                Output("shading.affected_modules", high.affected, "-"),
                Output("shading.obstacles", [vars(o) for o in p.obstacles], "m", "input"),
                Output("shading.height_losses", {f"{h:g}": r.loss_pct for h, r in study.heights.items()}, "%"),
                Output("shading.obstacle_loss", study.heights[p.design_height_m].loss_pct, "%")]

    def markers(self, p, results):
        return Presenter(p, results.inputs, results.study).markers()

    def serialize(self, p, results):
        return record.build(results.study)

    def figures(self, p, results, directory):
        return figures.draw(p, results.inputs, results.study, directory)

    def warnings(self, p, results):
        return ["obstacle positions were measured on an aerial image and their height is unknown; survey them."]
