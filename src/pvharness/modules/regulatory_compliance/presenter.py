"""Spanish texts of the report. All wording comes from the inputs."""
from pvharness.core.formatting import bold, table_row

SINGLE = ("LOCATION", "GENERATOR", "INVERTERS", "REGIME", "EARTHING", "STORAGE", "CONNECTION_CONTEXT",
          "REGULATORY_NOTE", "REFERENCES", "INPUT_LOCATION", "INPUT_GENERATOR", "INPUT_INVERTERS", "INPUT_REGIME")


class Presenter:
    def __init__(self, parameters, facts, study):
        self.p, self.facts, self.study = parameters, facts, study
        self.text = parameters.text

    def _fill(self, text):
        return text.format(**self.facts)

    def _table(self, headers, rows):
        lines = [table_row(*[bold(h) for h in headers]), "|" + "---|" * len(headers)]
        return "\n".join(lines + [table_row(*row) for row in rows])

    def _state(self, row):
        label = self.text["states"][row.state]
        return f"{label} {self._fill(row.note)}" if row.note else label

    def _matrix(self, name):
        rows = self.study.of(name)
        if name == "regulatory":
            return self._table(self.text["regulatory_headers"],
                               [[self._fill(r.standard), self._fill(r.compliance), self._state(r)] for r in rows])
        return self._table(self.text["headers"], [[self._fill(r.standard), self._fill(r.requirement),
                                                   self._fill(r.compliance), self._state(r)] for r in rows])

    def _counts(self):
        counts = self.study.counts
        lines = [table_row(*[bold(h) for h in self.text["count_headers"]]), "|---|:---:|"]
        lines += [table_row(self.text["states"][state], count) for state, count in counts.items() if count]
        return "\n".join(lines)

    def _conclusion(self):
        kind = "with_failures" if self.study.counts["fail"] else "without_failures"
        wind = any(r.check == "wind_module" and r.state != "pass" for r in self.study.rows)
        conditions = [self._fill(self.text["wind_condition"])] if wind else []
        conditions += [self._fill(c) for c in self.text["other_conditions"]]
        joined = conditions[0] if len(conditions) == 1 else (
            ", ".join(conditions[:-1]) + " " + self.text["and_word"] + " " + conditions[-1])
        return self._fill(self.text["conclusion"][kind]).replace("[conditions]", joined)

    def markers(self):
        values = {name: self._fill(self.text[name.lower()]) for name in SINGLE}
        values.update({f"TABLE_{name.upper()}": self._matrix(name) for name in self.p.tables})
        values.update(
            TABLE_CRITERIA=self._table(self.text["criteria_headers"], self.text["criteria"]),
            VERIFICATIONS="\n".join("- " + self._fill(v) for v in self.p.verifications),
            TABLE_COUNTS=self._counts(), CONCLUSION=self._conclusion())
        return values
