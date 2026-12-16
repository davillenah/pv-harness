"""Plugin facade of the glare study."""
from dataclasses import asdict

from pvharness.contracts.envelope import Output
from pvharness.core.module import Module
from pvharness.modules.glare_study import domain, parameters
from pvharness.modules.glare_study.presenter import Presenter


class GlareStudyModule(Module):
    def parse(self, raw):
        return parameters.parse(raw)

    def compute(self, p, r):
        return domain.run(p, float(r["site.latitude"]), float(r["array.tilt"]), float(r["array.azimuth"]))

    def outputs(self, p, results):
        return [Output("glare.minutes", {e.name: e.minutes for e in results}, "min/year")]

    def markers(self, p, results):
        return Presenter(p, results).markers()

    def serialize(self, p, results):
        return dict(receptors=[asdict(e) for e in results])
