"""Plugin facade of the plane losses."""
from dataclasses import dataclass
from pathlib import Path

from pvharness.contracts.envelope import Output
from pvharness.core import language
from pvharness.core.formatting import compact, number
from pvharness.core.module import Module
from pvharness.core.storage import read_json
from pvharness.modules.energy_yield.site import parameters
from pvharness.shared import incidence


@dataclass(frozen=True)
class Site:
    latitude: float
    tilt: float
    azimuth: float
    albedo: float


@dataclass(frozen=True)
class Results:
    site: Site
    incidence_pct: float


def _words():
    return read_json(Path(__file__).parent / f"words.{language.current()}.json")


class SiteLossesModule(Module):
    def parse(self, raw):
        return parameters.parse(raw)

    def compute(self, p, requirements):
        r = requirements
        site = Site(r["site.latitude"], r["array.tilt"], r["array.azimuth"], r["array.albedo"])
        days = [(incidence.day(site, m, p.min_cos_zenith), m["days"]) for m in r["solar.monthly"]]
        return Results(site, incidence.incidence_loss(p.incidence_b0, p.min_cos_zenith, days))

    def outputs(self, p, results):
        declared = p.obstacle_loss_pct
        found = [Output("shading.incidence_loss", results.incidence_pct, "%"),
                 Output("shading.obstacle_basis", "not-evaluated" if declared is None else "declared", "-", "input")]
        if declared is not None:
            found.append(Output("shading.obstacle_loss", declared, "%", "input"))
        return found

    def markers(self, p, results):
        words, declared = _words(), p.obstacle_loss_pct
        obstacles = words["not_evaluated"] if declared is None else words["declared"].format(loss=number(declared))
        return {"TILT": compact(round(results.site.tilt, 2)), "AZIMUTH": compact(round(results.site.azimuth, 2)),
                "B0": compact(p.incidence_b0), "INCIDENCE_LOSS": number(results.incidence_pct),
                "OBSTACLES": obstacles}

    def serialize(self, p, results):
        return dict(incidence_loss_pct=results.incidence_pct, obstacle_loss_pct=p.obstacle_loss_pct)

    def blockers(self, p, results):
        return [_words()["not_evaluated"]] if p.obstacle_loss_pct is None else []
