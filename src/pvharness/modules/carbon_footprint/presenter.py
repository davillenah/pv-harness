"""Presenter: carbon footprint -> text of every template marker."""
from pathlib import Path

from pvharness.core import language
from pvharness.core.formatting import bold, grouped, number, table_row
from pvharness.core.storage import read_json


def words():
    return read_json(Path(__file__).parent / f"words.{language.current()}.json")


class Presenter:
    def __init__(self, study, grid):
        self.s, self.grid, self.w = study, grid, words()

    def _table(self):
        w = self.w
        lines = [table_row(*[bold(h) for h in w["headers"]]), "|:---|:---:|:---:|:---:|:---|"]
        for l in self.s.lines:
            lines.append(table_row(l.item, f"{number(l.units, 1) if l.basis == 'kwp' else grouped(l.units)} {w['bases'][l.basis]}", number(l.kg_co2e, 1),
                                   number(l.total_t, 2), l.source))
        lines.append(table_row(bold(w["total"]), "", "", bold(number(self.s.embodied_t, 2)), ""))
        return "\n".join(lines)

    def _balance(self):
        s, w = self.s, self.w
        if self.grid is None:
            return w["balance_open"]
        payback = w["payback"].format(years=number(s.payback_years, 1)) if s.payback_years is not None \
            else w["no_payback"]
        return w["balance"].format(factor=number(self.grid["kg_kwh"], 3), source=self.grid["source"],
                                   year=self.grid["year"], first=number(s.avoided_first_year_t, 1),
                                   lifetime=grouped(s.avoided_lifetime_t), payback=payback)

    def markers(self):
        s = self.s
        return {"TABLE": self._table(), "EMBODIED": number(s.embodied_t, 1), "PER_KWP": grouped(s.per_kwp_kg),
                "LIFETIME": grouped(s.lifetime_kwh / 1000), "INTENSITY": number(s.intensity_g_kwh, 1),
                "BALANCE": self._balance()}
