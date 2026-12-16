"""Presenter: glare exposure of every receptor -> text of every template marker."""
from pathlib import Path

from pvharness.core import language
from pvharness.core.formatting import bold, grouped, number, table_row
from pvharness.core.storage import read_json


def words():
    return read_json(Path(__file__).parent / f"words.{language.current()}.json")


def clock(hours):
    whole = int(hours)
    return f"{whole:02d}:{round((hours - whole) * 60):02d}"


class Presenter:
    def __init__(self, parameters, exposures):
        self.p, self.e, self.w = parameters, exposures, words()

    def _receptors(self):
        w = self.w
        lines = [table_row(*[bold(h) for h in w["receptor_headers"]]), "|:---|:---|:---:|:---:|:---|"]
        lines += [table_row(r.name, r.kind, number(r.bearing_deg, 0), number(r.elevation_deg, 1), r.source)
                  for r in self.p.receptors]
        return "\n".join(lines)

    def _results(self):
        w = self.w
        lines = [table_row(*[bold(h) for h in w["result_headers"]]), "|:---|:---:|:---:|:---:|:---|:---|"]
        for e in self.e:
            window = f"{clock(e.first_hour)} – {clock(e.last_hour)}" if e.minutes else w["none"]
            months = ", ".join(w["months"][m - 1] for m in e.months) if e.months else w["none"]
            lines.append(table_row(e.name, grouped(e.minutes), str(e.days), grouped(e.longest_minutes), months, window))
        return "\n".join(lines)

    def _summary(self):
        reached = [e for e in self.e if e.minutes]
        if not reached:
            return self.w["no_glare"]
        return self.w["glare"].format(names=", ".join(e.name for e in reached))

    def markers(self):
        p = self.p
        return {"RECEPTORS": self._receptors(), "RESULTS": self._results(), "TOLERANCE": number(p.tolerance_deg, 1),
                "TOLERANCE_SOURCE": p.tolerance_source, "STEP": str(p.step_minutes), "SUMMARY": self._summary()}
