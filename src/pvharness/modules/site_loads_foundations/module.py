"""Plugin facade of the site loads and foundations."""
from dataclasses import dataclass

from pvharness.contracts.envelope import Output
from pvharness.core.module import Module
from pvharness.modules.site_loads_foundations import domain, parameters, presenter, record

OUTPUT_NAMES = {"snow": "snow.check", "corrosion": "corrosion.declared", "foundation": "foundation.checks",
                "water": "water.check", "dynamic": "dynamic.check"}


@dataclass(frozen=True)
class Results:
    study: domain.Study
    module_name: str
    safety_factor: float


class SiteLoadsFoundationsModule(Module):
    def parse(self, raw):
        return parameters.parse(raw)

    def compute(self, p, requirements):
        factor = requirements["design.conditions"]["load_safety_factor"]
        front = requirements["pv_module.mechanical"].get("front_test_load_pa")
        study = domain.run(p, front, factor, requirements.get("wind.global_uplift"),
                           requirements.get("installation.mounting") == "ground")
        return Results(study, requirements["pv_module.model"], factor)

    def outputs(self, p, results):
        data = record.build(results.study)
        return [Output(name, data[key], "-") for key, name in OUTPUT_NAMES.items()]

    def markers(self, p, results):
        return presenter.markers(p, results.study, results.module_name, results.safety_factor)

    def serialize(self, p, results):
        return record.build(results.study)

    def blockers(self, p, results):
        return presenter.open_matters(results.study)
