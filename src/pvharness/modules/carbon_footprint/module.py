"""Plugin facade of the carbon footprint."""
from dataclasses import asdict

from pvharness.contracts.envelope import Output
from pvharness.core.module import Module
from pvharness.modules.carbon_footprint import domain, parameters
from pvharness.modules.carbon_footprint.presenter import Presenter, words


def counts(r):
    """How many units each embodied factor applies to, from the design."""
    return dict(kwp=float(r["layout.dc_power"]), modules=int(r["layout.module_count"]),
                inverters=int(r["inverter.units"]), system=1)


class CarbonFootprintModule(Module):
    def parse(self, raw):
        return parameters.parse(raw)

    def compute(self, p, r):
        degradation, grid = r["production.degradation"], r.get("emissions.grid_factor")
        study = domain.run(p, counts(r), float(r["production.accumulated"]), float(degradation["annual_pct"]),
                           int(degradation["years"]), None if grid is None else float(grid["kg_kwh"]))
        return study, grid

    def outputs(self, p, results):
        study, _ = results
        return [Output("carbon.embodied_t", study.embodied_t, "t CO2e"),
                Output("carbon.payback_years", dict(years=study.payback_years), "years")]

    def markers(self, p, results):
        return Presenter(*results).markers()

    def serialize(self, p, results):
        return dict(study=asdict(results[0]), grid=results[1])

    def warnings(self, p, results):
        return [words()["no_grid"]] if results[1] is None else []
