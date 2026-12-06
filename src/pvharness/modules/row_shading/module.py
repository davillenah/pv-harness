"""Plugin facade of the shade between rows."""
from pathlib import Path

from pvharness.contracts.envelope import Output
from pvharness.core import language
from pvharness.core.formatting import bold, compact, number, table_row
from pvharness.core.module import Module
from pvharness.core.storage import read_json
from pvharness.modules.row_shading import domain
from pvharness.shared import hourly


def _words():
    return read_json(Path(__file__).parent / f"words.{language.current()}.json")


class RowShadingModule(Module):
    """It has no design parameters of its own: everything comes from the layout and the solar study."""

    def parse(self, raw):
        return None

    def compute(self, p, requirements):
        r = requirements
        plane = hourly.Plane(r["site.latitude"], r["array.tilt"], r["array.azimuth"], r["array.albedo"])
        rows = domain.rows_of(r["layout.placements"], r["layout.areas"][0]["id"], plane.tilt_deg)
        return domain.run(r["solar.monthly"], plane, rows), plane

    def outputs(self, p, results):
        return [Output("shading.rows_loss", results[0].annual_pct, "%")]

    def markers(self, p, results):
        study, plane = results
        words, rows = _words(), study.rows
        table = [table_row(*[bold(h) for h in words["headers"]]), "|:---|:---:|"]
        table += [table_row(name, number(value)) for name, value in zip(words["months"], study.monthly_pct)]
        return {"TILT": compact(round(plane.tilt_deg, 2)), "AZIMUTH": compact(round(plane.azimuth_deg, 2)),
                "ROWS": str(rows.count), "PITCH": number(rows.pitch_m), "DEPTH": number(rows.depth_m),
                "SLOPE": number(rows.slope_m), "ANNUAL_LOSS": number(study.annual_pct),
                "TABLE_MONTHS": "\n".join(table)}

    def serialize(self, p, results):
        study = results[0]
        return dict(rows=study.rows.count, pitch_m=study.rows.pitch_m, slope_m=study.rows.slope_m,
                    monthly_loss_pct=list(study.monthly_pct), annual_loss_pct=study.annual_pct)

    def blockers(self, p, results):
        return [_words()["limits"]] if results[0].annual_pct > 0 else []
