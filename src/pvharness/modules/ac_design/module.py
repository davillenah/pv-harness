"""Plugin facade of the AC electrical design."""
from dataclasses import dataclass

from pvharness.contracts.envelope import Output
from pvharness.core.module import Module
from pvharness.modules.ac_design import checks, domain, earthing, figures, parameters, record
from pvharness.modules.ac_design.presenter import Presenter


@dataclass(frozen=True)
class Context:
    source: domain.Source
    unit: dict
    load: dict
    grid: dict
    ac_power_kw: float
    modules: int
    module_power_w: float
    strings: int
    inverter_height_m: float
    connection: str = "zero-export"  # assumed when the installation is not described


@dataclass(frozen=True)
class Results:
    context: Context
    study: domain.Study


def gather(r):
    unit, load, grid, units = r["inverter.unit"], r["load.profile"], r["site.grid"], r["inverter.units"]
    source = domain.Source(units, unit["iac_nom_a"], unit["iac_max_a"], grid["line_voltage_v"], load["power_kw"],
                           r.get("installation.phases", 3), load.get("efficiency", 1.0), load.get("power_factor", 1.0),
                           r.get("installation.connection", "zero-export") != "zero-export")
    return Context(source, unit, load, grid, r["inverter.ac_power"], r["layout.module_count"],
                   r["pv_module.datasheet"]["pmax_w"], sum(len(i) for i in r["array.string_plan"]), r["dc.inverter_height"],
                   r.get("installation.connection", "zero-export"))


class AcDesignModule(Module):
    def parse(self, raw):
        return parameters.parse(raw)

    def compute(self, p, requirements):
        context = gather(requirements)
        return Results(context, domain.run(p, context.source))

    def outputs(self, p, results):
        study = results.study
        feeder = dict(section_mm2=study.cable.section_mm2, breaker_a=study.breaker_a,
                      main_breaker_a=study.main_breaker_a, length_m=p.feeder.length_m, rcd_ma=p.protection.rcd_ma,
                      short_circuit_ka=p.protection.short_circuit_ka, earthing=p.earthing_system,
                      voltage_v=p.nominal_voltage_v, drop_limit_pct=p.feeder.max_drop_pct,
                      coordinated=study.coordinated and study.drop_ok)
        tt = earthing.family(p.earthing_system) == "TT"  # the resistance criterion belongs to TT only
        found = [Output("ac.loss_pct", study.loss_pct, "%"),
                Output("ac.drop_max_pct", study.drop_pct, "%"),
                Output("ac.feeder", feeder, "-"),
                Output("ac.ct_ratio", f"{study.ct_primary_a:g}/{p.metering.ct_secondary_a:g}", "A")]
        if tt:
            found.insert(3, Output("ac.max_earth_resistance", study.max_earth_resistance_ohm, "ohm"))
        return found

    def markers(self, p, results):
        return Presenter(p, results.context, results.study).markers()

    def serialize(self, p, results):
        return record.build(p, results.context, results.study)

    def figures(self, p, results, directory):
        return figures.draw(p, results.context, results.study, directory)

    def blockers(self, p, results):
        return checks.open_matters(p, results.context)

    def warnings(self, p, results):
        study = results.study
        messages = ["short-circuit current at the connection point is assumed; confirm it with the utility."]
        if not study.coordinated:
            messages.append("feeder breaker and cable are not coordinated.")
        if not study.drop_ok:
            messages.append("feeder voltage drop exceeds the limit.")
        return messages
