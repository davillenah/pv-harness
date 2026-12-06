"""Plugin facade of the technical specification."""
from dataclasses import dataclass

from pvharness.contracts.envelope import Output
from pvharness.core.module import Module
from pvharness.modules.technical_specification import context, domain, parameters
from pvharness.modules.technical_specification.presenter import Presenter


@dataclass(frozen=True)
class Results:
    context: context.Context
    study: domain.Study


class TechnicalSpecificationModule(Module):
    def parse(self, raw):
        return parameters.parse(raw)

    def compute(self, p, requirements):
        gathered = context.build(requirements)
        return Results(gathered, domain.run(p, gathered.design))

    def outputs(self, p, results):
        found = [Output("specification.open_conditions", list(results.study.open_conditions), "-"),
                 Output("specification.issue_state", results.study.issue_state, "-")]
        if results.study.earth_limit_ohm is not None:  # without a limit of the arrangement or the owner there is none
            found.insert(0, Output("specification.earth_limit", results.study.earth_limit_ohm, "ohm"))
        return found

    def markers(self, p, results):
        return Presenter(p, results.context, results.study).markers()

    def serialize(self, p, results):
        study = results.study
        return dict(earth_limit_ohm=study.earth_limit_ohm, owner_governs=study.owner_governs,
                    open_conditions=list(study.open_conditions), terms=p.terms)

    def blockers(self, p, results):
        return Presenter(p, results.context, results.study).conditions()

    def warnings(self, p, results):
        count = len(results.study.open_conditions)
        return [f"the specification must not be issued: {count} conditions are open."] if count else []
