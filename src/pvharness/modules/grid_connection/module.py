"""Plugin facade of the grid connection study."""
from dataclasses import asdict, dataclass

from pvharness.contracts.envelope import Output
from pvharness.core.module import Module
from pvharness.modules.grid_connection import domain, parameters
from pvharness.modules.grid_connection.presenter import Presenter, words


@dataclass(frozen=True)
class Results:
    profile: dict
    study: domain.Study


class GridConnectionModule(Module):
    def parse(self, raw):
        return parameters.parse(raw)

    def compute(self, p, requirements):
        profile = requirements["grid.profile"]
        return Results(profile, domain.run(p, float(profile["line_voltage_v"]), float(requirements["inverter.ac_power"]),
                                           profile.get("export_limit_kw")))

    def outputs(self, p, results):
        s = results.study
        return [Output("connection.short_circuit_mva", s.short_circuit_mva, "MVA"),
                Output("connection.short_circuit_ratio", s.ratio, "-"),
                Output("connection.voltage_rise_pct", s.rise_pct, "%")]

    def markers(self, p, results):
        return Presenter(p, results).markers()

    def serialize(self, p, results):
        return asdict(results.study)

    def warnings(self, p, results):
        s, w = results.study, words()
        found = [] if s.rise_ok else [w["rise_fails"].format(rise=round(s.rise_pct, 2), limit=p.rise_limit_pct)]
        return found + ([] if s.ratio_ok else [w["ratio_fails"].format(ratio=round(s.ratio, 1), limit=p.min_ratio)])
