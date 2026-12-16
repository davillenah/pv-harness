"""Presenter: decommissioning plan -> text of every template marker."""
from pathlib import Path

from pvharness.core import language
from pvharness.core.formatting import bold, grouped, number, table_row
from pvharness.core.storage import read_json


def words():
    return read_json(Path(__file__).parent / f"words.{language.current()}.json")


class Presenter:
    def __init__(self, parameters, plan):
        self.p, self.plan, self.w = parameters, plan, words()

    def _mass(self, value):
        return self.w["undefined"] if value is None else grouped(value)

    def _table(self):
        w = self.w
        lines = [table_row(*[bold(h) for h in w["headers"]]), "|:---|:---:|:---:|:---|:---:|:---:|:---|"]
        for l in self.plan.lines:
            lines.append(table_row(w["kinds"][l.kind], l.quantity, self._mass(l.mass_kg), l.destination,
                                   number(l.recovery_pct, 0), self._mass(l.recovered_kg), l.source))
        lines.append(table_row(bold(w["total"]), "", bold(grouped(self.plan.mass_kg)), "", "",
                               bold(grouped(self.plan.recovered_kg)), ""))
        return "\n".join(lines)

    def markers(self):
        plan, w = self.plan, self.w
        note = w["complete"] if plan.complete else w["incomplete"].format(
            sections=", ".join(plan.unknown_sections) or w["kinds"]["modules"])
        cables = w["cables_source"].format(source=self.p.cable_source) if self.p.cable_source else w["cables_open"]
        share = 100 * plan.recovered_kg / plan.mass_kg if plan.mass_kg else 0.0
        return {"TABLE": self._table(), "MASS": grouped(plan.mass_kg), "RECOVERED": grouped(plan.recovered_kg),
                "SHARE": number(share, 1), "NOTE": note, "CABLES": cables}
