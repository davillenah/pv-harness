"""Texts of the specification. Wording that depends on the project comes from the inputs."""
from pvharness.core.formatting import bold, compact, table_row


class Presenter:
    def __init__(self, parameters, context, study):
        self.p, self.context, self.study = parameters, context, study
        self.text = parameters.text

    def _table(self, headers, rows):
        lines = [table_row(*[bold(h) for h in headers]), "|" + "---|" * len(headers)]
        return "\n".join(lines + [table_row(*row) for row in rows])

    def _terms(self):
        rows = []
        for name, value in self.p.terms.items():
            label, unit = self.text["terms"][name]
            rows.append([label, self.text["undefined"] if value is None else f"{compact(value)} {unit}"])
        return self._table(self.text["term_headers"], rows)

    def conditions(self):
        """Wording of every open condition."""
        values = dict(self.context.values, EARTH_LIMIT=compact(self.study.earth_limit_ohm),
                      TERMS=self.study.undefined_terms, LISTS=self.context.design.pending_list_items,
                      REQUIREMENTS=self.context.design.open_requirements)
        return [self.text["conditions"][key].format(**values) for key in self.study.open_conditions]

    def _numbered(self):
        listed = self.conditions()
        return "\n".join(f"{i}. {text}" for i, text in enumerate(listed, start=1)) or self.text["no_conditions"]

    def markers(self):
        source = "owner" if self.study.owner_governs else "arrangement"
        return {**self.context.values,
                "EARTH_LIMIT": compact(round(self.study.earth_limit_ohm)),
                "EARTH_SOURCE": self.text["earth_source"][source],
                "ISSUE_STATEMENT": self.text["issue"][self.study.issue_state],
                "TABLE_TERMS": self._terms(), "LIST_CONDITIONS": self._numbered()}
