"""Plugin facade of the inverter selection."""
from dataclasses import dataclass, replace
from pathlib import Path

from pvharness.contracts.envelope import Output
from pvharness.core import language
from pvharness.core.errors import ParameterError
from pvharness.core.formatting import number
from pvharness.core.module import Module
from pvharness.modules.inverter_selection import domain, figures, parameters, record
from pvharness.modules.inverter_selection.presenter import Presenter
from pvharness.core.storage import read_json
from pvharness.shared import basis, export_limit, hourly, tracker


def _words():
    return read_json(Path(__file__).parent / f"words.{language.current()}.json")


@dataclass(frozen=True)
class Context:
    plane: hourly.Plane
    months: tuple
    datasheet: dict
    cold_cell_c: float
    peak_irradiance_w_m2: float
    generator: domain.Generator
    phases: int = 3
    connection: str = "zero-export"  # assumed when the installation is not described


@dataclass(frozen=True)
class Results:
    context: Context
    study: domain.Study
    placed: object = None  # the parameters with the site data of the design basis
    limit_kw: object = None  # the declared export limit, when the project exports and declares one


def gather(r):
    sheet, electrical, conditions = r["pv_module.datasheet"], r["pv_module.electrical"], r["design.conditions"]
    generator = domain.Generator(r["layout.module_count"], sheet["pmax_w"], sheet["g_pmax_pct"], sheet["nmot_c"],
                                 electrical["p_pico_modulo"], electrical["voc_cold"], electrical["vmp_cold"],
                                 electrical["vmp_hot"])
    moving = tracker.orientation_from(r["tracker.tracking"]) if "tracker.tracking" in r else None
    plane = hourly.Plane(r["site.latitude"], r["array.tilt"], r["array.azimuth"], r["array.albedo"], moving)
    return Context(plane, tuple(r["solar.monthly"]), sheet, conditions["cold_cell_c"],
                   conditions["peak_irradiance_w_m2"], generator,
                   r.get("installation.phases", 3), r.get("installation.connection", "zero-export"))


def _references(unit):
    """The references of the data sheet that the inverter declares, under the names the contract publishes."""
    declared = dict(anti_islanding_reference=unit.anti_islanding, dc_rcd_type=unit.dc_rcd_type)
    return {name: value for name, value in declared.items() if value}


def _undeclared(unit, words):
    """Open matters for the references of the data sheet that the adopted inverter does not declare."""
    missing = (("anti_islanding_open", unit.anti_islanding), ("dc_rcd_open", unit.dc_rcd_type))
    return [words[key].format(model=unit.model) for key, value in missing if not value]


def _check_phases(p, phases):
    """Every candidate must feed the installation; an undeclared inverter is taken as three phase."""
    if phases is None:
        return
    wrong = [i.id for i in p.inverters if i.data.get("phases", 3) != phases]
    if wrong:
        raise ParameterError(f"inverter-selection.inverters {', '.join(wrong)}: phases differ from the installation "
                             f"({phases})")


class InverterSelectionModule(Module):
    def parse(self, raw):
        return parameters.parse(raw)

    def compute(self, p, requirements):
        _check_phases(p, requirements.get("installation.phases"))
        context = gather(requirements)
        p = replace(p, country=requirements["grid.country"], grid=requirements["grid.profile"],
                    load=basis.load_from(requirements["load.profile"]))
        limit = export_limit.declared_limit_kw(context.connection, p.grid)
        return Results(context, domain.run(p, context.plane, context.months, context.generator, limit), p, limit)

    def outputs(self, p, results):
        study = results.study
        chosen = study.chosen
        unit = chosen.configuration.inverter
        peak = domain.peak_condition_dc_kw(chosen, results.context.generator)
        clipping = dict(nominal_pct=chosen.nominal.clipping_pct, boosted_pct=chosen.boosted.clipping_pct,
                        boost=p.losses.irradiance_boost, peak_dc_kw=chosen.nominal.peak_dc_kw,
                        peak_dc_boost_kw=chosen.boosted.peak_dc_kw,
                        peak_condition_dc_kw=peak, peak_condition_boost_dc_kw=peak * p.losses.irradiance_boost)
        found = [Output("inverter.unit", dict(unit.data, brand=unit.brand, model=unit.model, **_references(unit)), "-",
                        "declared"),
                Output("inverter.units", chosen.configuration.units, "-"),
                Output("inverter.ac_power", chosen.ac_kw, "kW"),
                Output("inverter.dc_ac_ratio", chosen.ratio, "-"),
                Output("inverter.efficiency", unit.value("efficiency_euro_pct") / 100, "-", "declared"),
                Output("inverter.clipping", clipping, "%"),
                Output("inverter.modules", chosen.modules, "-"),
                Output("inverter.dc_power", chosen.dc_kwp, "kWp")]  # of the modules connected, not of those supplied
        if results.limit_kw is not None:
            found.append(Output("inverter.export_curtailment", dict(
                limit_kw=results.limit_kw, curtailed_kwh=chosen.nominal.curtailed_kwh,
                curtailed_pct=chosen.nominal.curtailed_kwh / chosen.nominal.energy_kwh * 100), "%"))
        return found

    def markers(self, p, results):
        return Presenter(results.placed, results.context, results.study).markers()

    def serialize(self, p, results):
        return record.build(results.placed, results.study)

    def figures(self, p, results, directory):
        return figures.draw(results.placed, results.context, results.study, directory)

    def blockers(self, p, results):
        study, words = results.study, _words()
        chosen = study.chosen
        found = []
        found += [m for m in (export_limit.open_matter(results.context.connection, results.placed.grid),) if m]
        found += _undeclared(chosen.configuration.inverter, words)
        if chosen.ratio < 1:
            found.append(words["ratio_below_one"].format(id=study.adopted, ac=number(chosen.ac_kw, 0),
                                                         kwp=number(chosen.dc_kwp), ratio=number(chosen.ratio)))
        peak = domain.peak_condition_dc_kw(chosen, results.context.generator)
        if peak > chosen.ac_kw:
            found.append(words["peak_clipping_open"].format(peak=number(peak, 1), ac=number(chosen.ac_kw, 1)))
        same = [(k, e) for k, e in study.evaluations.items() if k != study.adopted
                and e.eligible(p.max_dc_ac, p.min_dc_ac) and round(e.nominal.energy_kwh) == round(chosen.nominal.energy_kwh)
                and abs(e.ratio - 1) < abs(chosen.ratio - 1)]
        if same and chosen.ratio < 1:
            other, evaluation = min(same, key=lambda item: abs(item[1].ratio - 1))
            found.append(words["better_matched"].format(other=other, other_ratio=number(evaluation.ratio),
                                                        id=study.adopted))
        return found

    def warnings(self, p, results):
        study = results.study
        mode = "zero export mode and " if results.context.connection == "zero-export" else ""
        messages = [f"{mode}local approval of the inverter are not confirmed by the manufacturer."]
        if not study.eligible:
            messages.append("no inverter configuration meets every criterion; the adopted one is the closest.")
        if study.unit_cold_dc_kw > study.chosen.configuration.inverter.value("pdc_max_kw"):
            messages.append("cold clear-sky DC power exceeds the maximum PV input of the inverter.")
        if study.superseded:
            messages.append(_words()["superseded"].format(ids=", ".join(study.superseded)))
        return messages
