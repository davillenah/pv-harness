"""Plugin facade of the shade between rows."""
from pathlib import Path

from pvharness.contracts.envelope import Output
from pvharness.core import language
from pvharness.core.formatting import bold, compact, number, row_pitch, table_row
from pvharness.core.module import Module
from pvharness.core.storage import read_json
from pvharness.modules.energy_yield.rows import domain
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
        return domain.run_field(r["solar.monthly"], plane, r["layout.areas"], r["layout.placements"])

    def outputs(self, p, results):
        basis = "not-evaluated" if results.annual_pct is None else "calculated"
        found = [Output("rows.basis", basis, "-")]
        if results.annual_pct is not None:
            found.append(Output("rows.loss", results.annual_pct, "%"))
        return found

    def markers(self, p, results):
        words, surfaces = _words(), results.surfaces

        def each(value):
            return " / ".join(value(s) for s in surfaces)

        monthly = results.monthly_pct or [None] * len(words["months"])
        table = [table_row(*[bold(h) for h in words["headers"]]), "|:---|:---:|"]
        table += [table_row(name, "–" if value is None else number(value))
                  for name, value in zip(words["months"], monthly)]
        studied = results.annual_pct is not None
        values = {"TILT": each(lambda s: compact(round(s.tilt_deg, 2))), "AZIMUTH": each(lambda s: compact(round(s.azimuth_deg, 2))),
                  "ROWS": each(lambda s: str(s.rows.count)), "PITCH": each(lambda s: row_pitch(s.rows.pitch_m)),
                  "DEPTH": each(lambda s: number(s.rows.depth_m)), "SLOPE": each(lambda s: number(s.rows.slope_m))}
        return {"PARAMS": words["params_block"].format(**{k.lower(): v for k, v in values.items()}),
                "FIGURE": words["figure_block"], **values,
                **self._outcome(words, results, studied, table)}

    def _outcome(self, words, results, studied, table):
        """The result sentences and the monthly table."""
        return {"ANNUAL_LOSS": number(results.annual_pct) if studied else "–",
                "RESULT_SENTENCE": words["result"].format(loss=number(results.annual_pct)) if studied else words["no_result"],
                "CONCLUSION": words["conclusion"].format(loss=number(results.annual_pct), deduction=words["deducted"])
                if studied else words["not_deducted"], "TABLE_MONTHS": "\n".join(table)}

    def serialize(self, p, results):
        return dict(surfaces=[dict(name=s.name, modules=s.modules, rows=s.rows.count, pitch_m=s.rows.pitch_m,
                                   slope_m=s.rows.slope_m, reason=s.reason,
                                   annual_loss_pct=None if s.study is None else s.study.annual_pct)
                              for s in results.surfaces],
                    annual_loss_pct=results.annual_pct)

    def blockers(self, p, results):
        words = _words()
        found = [words[s.reason].format(area=s.name) for s in results.surfaces if s.reason]
        if results.annual_pct:
            found.append(words["limits"])
        return found
