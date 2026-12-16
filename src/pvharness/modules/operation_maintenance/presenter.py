"""Presenter: maintenance plan -> text of every template marker."""
from pathlib import Path

from pvharness.core import language
from pvharness.core.formatting import bold, compact, number, table_row
from pvharness.core.storage import read_json


def words():
    """Generic wording of the manual in its language."""
    return read_json(Path(__file__).parent / f"words.{language.current()}.json")


def _table(headers, rows):
    lines = [table_row(*[bold(h) for h in headers]), "|" + "---|" * len(headers)]
    return "\n".join(lines + [table_row(*row) for row in rows])


class Presenter:
    def __init__(self, results):
        self.r, self.counts, self.study, self.w = results.requirements, results.counts, results.study, words()

    def _tasks(self):
        scope = self.w["scope"]
        rows = [[t.group, t.task, f"{t.units} {scope[t.scope]}", compact(t.every_months), number(t.per_year, 1),
                 number(t.hours_per_year, 1), t.source] for t in self.study.tasks]
        return _table(self.w["task_headers"], rows)

    def _spares(self):
        if not self.study.spares:
            return self.w["no_spares"]
        scope = self.w["scope"]
        rows = [[s.item, f"{s.units} {scope[s.scope]}", str(s.quantity), s.source] for s in self.study.spares]
        return _table(self.w["spare_headers"], rows)

    def markers(self):
        sheet, unit = self.r["pv_module.datasheet"], self.r["inverter.unit"]
        warranty = sheet.get("product_warranty_years"), sheet.get("performance_warranty_years")
        blank = self.w["undefined"]
        return {
            "MODULES": str(self.counts["modules"]), "MODULE": f"{sheet['brand']} {sheet['model']}",
            "KWP": number(self.r["layout.dc_power"]), "STRINGS": str(self.counts["strings"]),
            "INVERTERS": str(self.counts["inverters"]), "INVERTER": f"{unit['brand']} {unit['model']}",
            "PRODUCT_WARRANTY": blank if warranty[0] is None else compact(warranty[0]),
            "PERFORMANCE_WARRANTY": blank if warranty[1] is None else compact(warranty[1]),
            "TABLE_TASKS": self._tasks(), "TABLE_SPARES": self._spares(),
            "ANNUAL_HOURS": number(self.study.annual_hours, 1),
        }
