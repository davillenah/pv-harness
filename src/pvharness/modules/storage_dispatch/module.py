"""Plugin facade of the grid-connected battery dispatch."""
from dataclasses import asdict, dataclass

from pvharness.contracts.envelope import Output
from pvharness.core.errors import ParameterError
from pvharness.core.module import Module
from pvharness.modules.storage_dispatch import domain, parameters
from pvharness.modules.storage_dispatch.presenter import Presenter


@dataclass(frozen=True)
class Results:
    parameters: object
    study: domain.Study


class StorageDispatchModule(Module):
    def parse(self, raw):
        return parameters.parse(raw)

    def compute(self, p, requirements):
        mean_day = requirements["production.mean_day"]
        if not mean_day.get("load_kw"):
            raise ParameterError("storage-dispatch: declare the 24 h load (energy-yield.production.use.daily_profile_kw)")
        return Results(p, domain.run(p, mean_day))

    def outputs(self, p, results):
        s = results.study
        return [Output("dispatch.self_consumption", dict(without=s.self_consumption_without,
                                                        with_battery=s.self_consumption_with), "-"),
                Output("dispatch.cycles_per_year", s.cycles, "cycles")]

    def markers(self, p, results):
        return Presenter(results).markers()

    def serialize(self, p, results):
        return asdict(results.study)
