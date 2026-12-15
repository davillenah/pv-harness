"""Texts of the specification. Wording that depends on the project comes from the inputs."""
from pathlib import Path

from pvharness.core import language
from pvharness.core.formatting import bold, compact, table_row
from pvharness.core.storage import read_json

DASH = "–"


def words():
    return read_json(Path(__file__).parent / f"words.{language.current()}.json")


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

    def _earth_limit(self):
        limit = self.study.earth_limit_ohm
        return DASH if limit is None else compact(round(limit))

    def conditions(self):
        """Wording of every open condition."""
        values = dict(self.context.values, EARTH_LIMIT=self._earth_limit(),
                      TERMS=self.study.undefined_terms, LISTS=self.context.design.pending_list_items,
                      REQUIREMENTS=self.context.design.open_requirements)
        return [self._condition(key).format(**values) for key in self.study.open_conditions]

    def _condition(self, key):
        """The wording of the project, or the one of the harness for the matters no project can foresee."""
        return self.text["conditions"].get(key) or words()["conditions"][key]

    def _numbered(self):
        listed = self.conditions()
        return "\n".join(f"{i}. {text}" for i, text in enumerate(listed, start=1)) or self.text["no_conditions"]

    def markers(self):
        no_limit = self.study.earth_limit_ohm is None
        source = words()["earth_source_loop"] if no_limit else self.text["earth_source"][
            "owner" if self.study.owner_governs else "arrangement"]
        wind = words()["wind"][self.context.wind_basis]
        return {**self.context.values, "WIND_SOURCE": wind["source"], "MODULE_TEST": wind["module_test"].format(
                    rear=self.context.values["REAR_TEST"]),
                "EARTH_LIMIT": self._earth_limit(),
                "EARTH_SOURCE": source,
                "ISSUE_STATEMENT": self.text["issue"][self.study.issue_state],
                "TABLE_TERMS": self._terms(), "LIST_CONDITIONS": self._numbered()}
