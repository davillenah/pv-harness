"""Texts of the lists. Wording comes from the inputs."""
from pvharness.core.formatting import bold, compact, grouped, number, table_row


def quantity_text(value, missing):
    return missing if value is None else compact(value)


class Presenter:
    def __init__(self, parameters, design, study):
        self.p, self.design, self.study = parameters, design, study
        self.text = parameters.text

    def numbered(self):
        return any(m.item for m in self.study.materials)

    def material_rows(self):
        rows = [[m.category, m.description, m.specification, quantity_text(m.quantity, self.text["undefined"]),
                 m.unit, self.text["state"][m.state]] for m in self.study.materials]
        if self.numbered():  # the item number links each row with the quotation sheet
            rows = [[m.item or "–"] + row for m, row in zip(self.study.materials, rows)]
        return rows

    def material_headers(self):
        headers = list(self.text["material_headers"])
        return [self.text["item_header"]] + headers if self.numbered() else headers

    def cable_rows(self):
        missing = self.text["undefined"]
        return [[c.code, c.service, c.origin, c.destination, c.cable, c.section,
                 missing if c.length_m is None else number(c.length_m, 1), self.text["state"][c.state]]
                for c in self.study.cables]

    def _table(self, headers, rows):
        lines = [table_row(*[bold(h) for h in headers]), "|" + "---|" * len(headers)]
        return "\n".join(lines + [table_row(*row) for row in rows])

    def markers(self):
        facts = self.design.facts
        return {
            "N": str(facts["modules"]), "KWP": number(facts["kwp"]), "INVERTERS": str(facts["inverters"]),
            "STRINGS": str(facts["strings"]), "DC_TOTAL": grouped(self.study.dc_total_m),
            "AC_TOTAL": grouped(self.study.ac_total_m), "PENDING": str(self.study.pending),
            "TABLE_MATERIALS": self._table(self.material_headers(), self.material_rows()),
            "TABLE_CABLES": self._table(self.text["cable_headers"], self.cable_rows()),
        }
