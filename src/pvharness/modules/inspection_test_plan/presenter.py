"""Presenter: inspection and test plan -> text of every template marker."""
from pathlib import Path

from pvharness.core import language
from pvharness.core.formatting import bold, table_row
from pvharness.core.storage import read_json


def words():
    return read_json(Path(__file__).parent / f"words.{language.current()}.json")


class Presenter:
    def __init__(self, results):
        self.rows, self.w = results, words()

    def _table(self):
        w = self.w
        lines = [table_row(*[bold(h) for h in w["headers"]]), "|" + ":---|" * len(w["headers"])]
        for number, (a, units) in enumerate(self.rows, 1):
            lines.append(table_row(str(number), a.stage, a.activity, a.criterion, a.reference, w["points"][a.point],
                                   w["scope"][a.scope].format(n=units), a.record))
        return "\n".join(lines)

    def markers(self):
        holds = sum(n for a, n in self.rows if a.point == "H")
        sources = sorted({a.source for a, _ in self.rows})
        return {"TABLE": self._table(), "COUNT": str(len(self.rows)), "HOLDS": str(holds),
                "SOURCES": "; ".join(sources)}
