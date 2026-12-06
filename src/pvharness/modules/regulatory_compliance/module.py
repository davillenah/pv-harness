"""Plugin facade of the regulatory compliance matrix."""
from dataclasses import dataclass
from pathlib import Path

from pvharness.contracts.envelope import Output
from pvharness.core import language
from pvharness.core.module import Module
from pvharness.core.storage import read_json
from pvharness.modules.regulatory_compliance import domain, facts, figures, parameters
from pvharness.modules.regulatory_compliance.presenter import Presenter


@dataclass(frozen=True)
class Results:
    facts: dict
    study: domain.Study
    wind_studied: bool = True


def gather(r):
    # without a wind study the requirement on the module against wind cannot be met: it stays open
    return domain.Evidence(r["dc.checks"], r["ac.feeder"], r.get("wind.module_capacity_ok", False),
                           r["pv_module.checks"])


class RegulatoryComplianceModule(Module):
    def parse(self, raw):
        return parameters.parse(raw)

    def compute(self, p, requirements):
        return Results(facts.build(requirements), domain.run(p, gather(requirements)),
                       "wind.module_capacity_ok" in requirements)

    def outputs(self, p, results):
        study = results.study
        pending = [dict(standard=row.standard.format(**results.facts), state=row.state) for row in study.open_rows]
        return [Output("compliance.counts", study.counts, "-"),
                Output("compliance.open_items", pending, "-")]

    def markers(self, p, results):
        return Presenter(p, results.facts, results.study).markers()

    def serialize(self, p, results):
        return dict(counts=results.study.counts, rows=[vars(row) for row in results.study.rows])

    def figures(self, p, results, directory):
        return figures.draw(p, results.study, directory)

    def blockers(self, p, results):
        found = [row.standard.format(**results.facts) for row in results.study.open_rows]
        if not results.wind_studied:
            found.append(read_json(Path(__file__).parent / f"words.{language.current()}.json")["wind_not_studied"])
        return found

    def warnings(self, p, results):
        counts = results.study.counts
        messages = [f"{counts['pending']} requirements pending and {counts['conditional']} conditional; "
                    "a licensed professional must review and sign."]
        if counts["fail"]:
            messages.append(f"{counts['fail']} requirements are NOT met.")
        return messages
