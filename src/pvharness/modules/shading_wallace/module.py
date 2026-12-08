"""Plugin facade of the sky-cell shading method."""
from dataclasses import dataclass, replace

from pvharness.contracts.envelope import Output
from pvharness.core.errors import ParameterError
from pvharness.core.module import Module
from pvharness.modules.shading_wallace import domain, figures, parameters, record, sky
from pvharness.modules.shading_wallace.presenter import Presenter

TILT_TOLERANCE = 10
AZIMUTH_TOLERANCE = 15


@dataclass(frozen=True)
class Results:
    requirements: dict
    site: domain.Site
    study: domain.Study


def gather(r):
    losses = {float(height): value for height, value in r["shading.height_losses"].items()}
    return domain.Site(r["site.latitude"], r["array.azimuth"], r["layout.module_count"], r["layout.occupied_length"],
                       r["structure.geometry"]["length_m"], tuple(r["shading.obstacles"]), losses)


class ShadingWallaceModule(Module):
    def parse(self, raw):
        return parameters.parse(raw)

    def derive(self, p, requirements, derived):
        """The sky cells depend only on the latitude and the declinations: calculated once, reused until they change."""
        skies = {}
        for slot, latitude in (("validation", p.validation.latitude_deg), ("site", requirements["site.latitude"])):
            arrays = derived.arrays(f"wallace-sky-{slot}", dict(latitude=latitude, declinations=p.declinations),
                                    lambda latitude=latitude: sky.Sky(latitude, p.declinations).to_arrays())
            skies[latitude] = sky.Sky.from_arrays(arrays)
        return replace(p, skies=skies)

    def compute(self, p, requirements):
        site = gather(requirements)
        missing = [h for h in p.highlight_heights_m if h not in site.ray_tracing_pct]
        if missing:
            raise ParameterError(f"shading-wallace.highlight_heights_m: {missing} not studied by shading")
        return Results(dict(requirements), site, domain.run(p, site))

    def outputs(self, p, results):
        study = results.study
        return [Output("wallace.height_losses", {f"{h:g}": r.loss_pct for h, r in study.heights.items()}, "%"),
                Output("wallace.validation", dict(computed_pct=study.validation_pct,
                                                  published_pct=p.validation.published_pct), "%")]

    def markers(self, p, results):
        return Presenter(p, results.requirements, results.study).markers()

    def serialize(self, p, results):
        return record.build(p, results.study)

    def figures(self, p, results, directory):
        return figures.draw(p, results.site, results.study, directory)

    def warnings(self, p, results):
        tilt, azimuth = results.requirements["array.tilt"], results.requirements["array.azimuth"]
        messages = []
        if (abs(tilt - p.table.tilt_deg) > TILT_TOLERANCE
                or abs(azimuth - p.table.azimuth_deg) > AZIMUTH_TOLERANCE):
            messages.append("the reference table is far from the adopted plane; select a closer table.")
        difference = abs(results.study.validation_pct - p.validation.published_pct)
        messages.append(f"the published worked example is reproduced within {difference:.1f} points.")
        return messages
