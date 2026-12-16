"""Presenter: register -> text of every template marker."""
from pathlib import Path

from pvharness.core import language
from pvharness.core.formatting import bold, table_row
from pvharness.core.storage import read_json


def words():
    return read_json(Path(__file__).parent / f"words.{language.current()}.json")


def _table(headers, rows):
    return "\n".join([table_row(*[bold(h) for h in headers]), "|" + ":---|" * len(headers)]
                     + [table_row(*row) for row in rows])


class Presenter:
    def __init__(self, parameters, register):
        self.p, self.r, self.w = parameters, register, words()

    def _years(self, value):
        return self.w["undefined"] if value is None else self.w["years"].format(years=f"{value:g}")

    def _equipment(self):
        w = self.w
        rows = [[w["kinds"][e.kind], f"{e.brand} {e.model}".strip() or w["undefined"], str(e.quantity),
                 ", ".join(e.certificates), self._years(e.product_warranty_years),
                 "–" if e.kind == "inverters" else self._years(e.performance_warranty_years)]
                for e in self.r.equipment]
        return _table(w["equipment_headers"], rows)

    def _modules(self):
        rows = [[string, str(inverter), module, "", ""] for string, inverter, module in self.r.modules]
        return _table(self.w["module_headers"], rows)

    def _inverters(self):
        return _table(self.w["inverter_headers"], [[f"INV-{n}", "", "", ""] for n in self.r.inverters])

    def markers(self):
        p, w = self.p, self.w
        warranty = w["warranty_declared"].format(years=f"{p.inverter_warranty_years:g}", source=p.warranty_source) \
            if p.inverter_warranty_years is not None else w["warranty_open"]
        return {"EQUIPMENT": self._equipment(), "CERT_SOURCE": p.certificates_source, "WARRANTY": warranty,
                "MODULE_SHEET": self._modules(), "INVERTER_SHEET": self._inverters(),
                "MODULE_COUNT": str(len(self.r.modules)), "INVERTER_COUNT": str(len(self.r.inverters))}
