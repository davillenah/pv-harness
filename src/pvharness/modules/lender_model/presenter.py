"""Presenter: lender model -> text of every template marker."""
from pathlib import Path

from pvharness.core import language
from pvharness.core.formatting import bold, grouped, number, table_row
from pvharness.core.storage import read_json


def words():
    return read_json(Path(__file__).parent / f"words.{language.current()}.json")


class Presenter:
    def __init__(self, parameters, results):
        self.p, self.s, self.money, self.w = parameters, results.study, results.money, words()

    def _ratio(self, value):
        return self.w["undefined"] if value is None else number(value, 2)

    def _table(self):
        w = self.w
        rows = [table_row(*[bold(h) for h in w["headers"]]), "|" + "---|" * len(w["headers"])]
        for y in self.s.years:
            rows.append(table_row(str(y.year), grouped(y.energy_p50), grouped(y.cfads_p50), grouped(y.cfads_p90),
                                  grouped(y.service), self._ratio(y.dscr_p50), self._ratio(y.dscr_p90)))
        return "\n".join(rows)

    def _conclusion(self):
        s, w = self.s, self.w
        limit = w["by_gearing"] if s.limited_by_gearing else w["by_coverage"]
        return w["conclusion"].format(debt=grouped(s.debt), gearing=number(s.gearing * 100, 1), limit=limit,
                                      p90=self._ratio(s.min_dscr("p90")), p50=self._ratio(s.min_dscr("p50")),
                                      equity=grouped(s.capex - s.debt))

    def markers(self):
        p, w = self.p, self.w
        common = {"RATE": number(p.interest_rate * 100, 2), "TENOR": str(p.tenor_years),
                  "DSCR50": number(p.target_dscr_p50, 2), "DSCR90": number(p.target_dscr_p90, 2),
                  "GEARING_MAX": number(p.max_gearing * 100, 1), "SOURCE": p.source}
        if self.s is None:
            pending = w["undefined"]
            return {**common, "CAPEX": pending, "OPEX": pending, "TARIFF": pending, "P90_RATIO": pending,
                    "CAPACITY": pending, "DEBT": pending, "GEARING": pending, "MIN50": pending, "MIN90": pending,
                    "MEAN50": pending, "MEAN90": pending, "TABLE": w["no_table"], "CONCLUSION": w["pending_conclusion"]}
        s = self.s
        return {**common, "CAPEX": grouped(s.capex), "OPEX": grouped(float(self.money["opex_annual"])),
                "TARIFF": number(float(self.money["tariff"]), 3), "P90_RATIO": number(s.p90_ratio, 3),
                "CAPACITY": grouped(s.capacity), "DEBT": grouped(s.debt), "GEARING": number(s.gearing * 100, 1),
                "MIN50": self._ratio(s.min_dscr("p50")), "MIN90": self._ratio(s.min_dscr("p90")),
                "MEAN50": self._ratio(s.mean_dscr("p50")), "MEAN90": self._ratio(s.mean_dscr("p90")),
                "TABLE": self._table(), "CONCLUSION": self._conclusion()}
