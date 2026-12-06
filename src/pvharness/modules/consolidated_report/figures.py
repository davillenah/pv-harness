"""Figures of the consolidated report, drawn from the published results."""
from pvharness.modules.consolidated_report import matters
from pvharness.shared import charts, diagrams, single_line

ZONES = ("G", "A", "B", "C")


def _system(r):
    sheet, feeder = r["pv_module.datasheet"], r["ac.feeder"]
    return single_line.System(
        r["inverter.modules"], sheet["pmax_w"], sum(len(i) for i in r["dc.string_plan"]), r["inverter.units"],
        r["inverter.unit"]["pac_nom_kw"], feeder["breaker_a"], feeder["rcd_ma"], r["load.profile"]["power_kw"],
        feeder["voltage_v"], feeder["earthing"], r["ac.ct_ratio"],
        r.get("installation.connection", "zero-export") == "zero-export",
        feeder["earthing"] != "IT", r.get("installation.connection", "zero-export") != "export")


def _indicators(items, facts, directory):
    width = 2.4
    figure, axis = diagrams.canvas(11, 2.8, width * len(items), 3)
    for index, (value, label) in enumerate(items):
        diagrams.box(axis, index * width + 0.05, 0.6, width - 0.2, 1.9, value.format(**facts),
                     label.format(**facts), "box", "edge", 12)
    return diagrams.save(figure, directory, "key_indicators")


def _zones(text, requirements, directory):
    if "wind.zones" not in requirements:
        return diagrams.note(matters.figure_text("figure_wind"), directory, "zone_pressures")
    zones = requirements["wind.zones"]
    return charts.zone_pressures([text["zones"][z] for z in ZONES], [zones[z]["pressure_kpa"] for z in ZONES],
                                 [-zones[z]["suction_kpa"] for z in ZONES], text, directory, "zone_pressures")


def draw(parameters, requirements, facts, directory):
    text = parameters.text["figure"]
    monthly = dict(title=text["monthly_title"], energy=text["energy"])
    return [
        single_line.draw(text["line"], _system(requirements), directory, "general_scheme"),
        _indicators(text["indicators"], facts, directory),
        charts.monthly_energy(text["months"], requirements["production.monthly"], monthly, directory,
                              "monthly_production"),
        _zones(text, requirements, directory),
        diagrams.flow(parameters.sequence, directory, "engineering_sequence", 4)]
