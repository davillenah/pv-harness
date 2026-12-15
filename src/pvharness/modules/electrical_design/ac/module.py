"""Plugin facade of the AC electrical design."""
from dataclasses import dataclass, replace

from pvharness.contracts.envelope import Output
from pvharness.core.module import Module
from pvharness.knowledge import cable_tables
from pvharness.modules.electrical_design.ac import checks, coordination, domain, figures, parameters, record
from pvharness.modules.electrical_design.ac.presenter import Presenter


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
    earthing_system: str
    rcd_ma: float
    connection: str = "zero-export"  # assumed when the installation is not described


@dataclass(frozen=True)
class Results:
    context: Context
    study: domain.Study
    fault: object = None  # domain.FaultStudy, or None while its data are missing
    raceways: tuple = ()  # with the cable counts the design gives (CHG-247)


def ct_ratio(p, study):
    """The ratio of the meter transformers, or None when the installation has no export control."""
    if study.ct_primary_a is None:
        return None
    return f"{study.ct_primary_a:g}/{p.metering.ct_secondary_a:g}"


def gather(r):
    unit, load, grid, units = r["inverter.unit"], r["load.profile"], r["grid.profile"], r["inverter.units"]
    source = domain.Source(units, unit["iac_nom_a"], unit["iac_max_a"], grid["line_voltage_v"], load["power_kw"],
                           r.get("installation.phases", 3), load.get("efficiency", 1.0), load.get("power_factor", 1.0),
                           r.get("installation.connection", "zero-export") != "zero-export")
    return Context(source, unit, load, grid, r["inverter.ac_power"], r["inverter.modules"],
                   r["pv_module.datasheet"]["pmax_w"], sum(len(i) for i in r["dc.string_plan"]), r["dc.inverter_height"],
                   r["earthing.system"], r["protection.rcd_ma"],
                   r.get("installation.connection", "zero-export"))


class AcDesignModule(Module):
    def parse(self, raw):
        p = parameters.parse(raw)
        if p.feeder.sun_exposed:  # the factor of the stored standard, so the study and the memo state the same one
            p = replace(p, feeder=replace(p.feeder, sun_factor=cable_tables.load_sun_factor()))
        return p

    def compute(self, p, requirements):
        context = gather(requirements)
        p = replace(p, tables=cable_tables.load_feeder())
        study = domain.run(p, context.source)
        raceways = coordination.resolved(p.raceways, requirements.get("dc.strings", ()), context.source.units)
        return Results(context, study, domain.fault_study(p, context.source, study.cable), raceways)

    def outputs(self, p, results):
        study = results.study
        feeder = dict(section_mm2=study.cable.section_mm2, breaker_a=study.breaker_a,
                      main_breaker_a=study.main_breaker_a, length_m=p.feeder.length_m, rcd_ma=results.context.rcd_ma,
                      short_circuit_ka=p.protection.short_circuit_ka, earthing=results.context.earthing_system,
                      voltage_v=p.nominal_voltage_v, drop_limit_pct=p.feeder.max_drop_pct,
                      coordinated=study.coordinated and study.drop_ok)
        found = [Output("ac.loss_pct", study.loss_pct, "%"),
                Output("ac.drop_max_pct", study.drop_pct, "%"),
                Output("ac.feeder", feeder, "-")]
        if study.ct_primary_a is not None:  # no meter without export control (CHG-250)
            found.append(Output("ac.ct_ratio", ct_ratio(p, study), "A"))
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
