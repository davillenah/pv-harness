"""Plugin facade of the irradiation of surfaces with their own plane."""
from dataclasses import asdict
from pathlib import Path

from pvharness.contracts.envelope import Output
from pvharness.core import language
from pvharness.core.formatting import bold, compact, number, table_row
from pvharness.core.module import Module
from pvharness.core.storage import read_json
from pvharness.modules.surface_planes import domain
from pvharness.shared import hourly


def _words():
    return read_json(Path(__file__).parent / f"words.{language.current()}.json")


class SurfacePlanesModule(Module):
    """It has no design parameters of its own: everything comes from the layout and the solar study."""

    def parse(self, raw):
        return None

    def compute(self, p, requirements):
        r = requirements
        reference = hourly.Plane(r["site.latitude"], r["array.tilt"], r["array.azimuth"], r["array.albedo"])
        return domain.run(r["solar.monthly"], reference, r["layout.areas"])

    def outputs(self, p, results):
        return [Output("planes.loss", results.loss_pct, "%"),
                Output("planes.monthly_ratio", list(results.monthly_ratio), "-")]

    def markers(self, p, results):
        words = _words()
        table = [table_row(*[bold(h) for h in words["headers"]]), "|:---|:---:|:---:|:---:|:---:|"]
        table += [table_row(s.name, compact(round(s.tilt_deg, 2)), compact(round(s.azimuth_deg, 2)), number(s.kwp),
                            number(s.ratio * 100, 1)) for s in results.surfaces]
        return {"TABLE_SURFACES": "\n".join(table), "PLANES_LOSS": number(results.loss_pct)}

    def serialize(self, p, results):
        return asdict(results)

    def blockers(self, p, results):
        return [_words()["limits"]] if any(abs(s.ratio - 1) > 1e-6 for s in results.surfaces) else []
