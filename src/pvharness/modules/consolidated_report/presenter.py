"""Spanish texts of the report. All project wording comes from the inputs."""
from pvharness.core.formatting import bold, table_row

PARAGRAPHS = ("INTRODUCTION", "CRITICAL_SUMMARY", "SOLAR", "MODULES", "LAYOUT", "WIND", "SHADING", "INVERTERS",
              "DC_DESIGN", "AC_DESIGN")
TABLES = ("hypotheses", "production", "results", "input")


class Presenter:
    def __init__(self, parameters, facts, study):
        self.p, self.facts, self.study = parameters, facts, study
        self.text = parameters.text

    def _fill(self, text):
        return text.format(**self.facts)

    def _table(self, name):
        table = self.text["tables"][name]
        headers = table["headers"]
        lines = [table_row(*[bold(h) for h in headers]), "|" + "---|" * len(headers)]
        return "\n".join(lines + [table_row(*[self._fill(c) for c in row]) for row in table["rows"]])

    def markers(self):
        values = {name: self._fill(self.text[name.lower()]) for name in PARAGRAPHS}
        values.update({f"TABLE_{name.upper()}": self._table(name) for name in TABLES})
        values["DESCRIPTION"] = "\n".join("- " + self._fill(line) for line in self.text["description"])
        values["PENDING"] = "\n".join(f"{i}. {self._fill(item.text)}"
                                      for i, item in enumerate(self.study.pending, start=1))
        verdict = self.text["viable" if self.study.electrical_ok else "not_viable"]
        wind = self.text["wind_ok" if self.study.wind_module_ok else "wind_open"]
        values["CONCLUSION"] = self._fill(f"{verdict} {wind}")
        return values
