"""Figures of the AC design."""
from pvharness.core.formatting import number
from pvharness.modules.electrical_design.ac import domain
from pvharness.shared import diagrams, single_line

LENGTH_SAMPLES = 12


def _drop_curve(parameters, context, study, directory):
    plt, colors = diagrams.pyplot(), diagrams.PALETTE
    text, feeder = parameters.text["figure"], parameters.feeder
    top = 4 * feeder.length_m
    lengths = [feeder.length_m / 3 + i * (top - feeder.length_m / 3) / (LENGTH_SAMPLES - 1)
               for i in range(LENGTH_SAMPLES)]

    def percent(length):
        drop = domain.voltage_drop(context.source.iac_max_a, length, study.cable.resistance_ohm_km,
                                   context.source.phases)
        return drop / context.source.line_voltage_v * 100

    figure, axis = plt.subplots(figsize=(9, 3.8))
    axis.plot(lengths, [percent(v) for v in lengths], color=colors["blue"], lw=2.5)
    axis.axhline(feeder.max_drop_pct, color=colors["bad"], ls="--")
    axis.axvline(feeder.length_m, color=colors["ok"], ls=":")
    axis.scatter([feeder.length_m], [study.drop_pct], color=colors["ok"], zorder=5)
    axis.text(1.05 * feeder.length_m, study.drop_pct * 1.5,
              text["point"].format(length=f"{feeder.length_m:g}", drop=number(study.drop_pct)),
              color=colors["ok"], fontsize=9)
    axis.text(0.7 * top, feeder.max_drop_pct * 1.04, text["limit"].format(value=f"{feeder.max_drop_pct:g}"),
              color=colors["bad"], fontsize=8)
    axis.set_xlabel(text["length"])
    axis.set_ylabel(text["drop"])
    axis.set_title(text["drop_title"].format(section=f"{study.cable.section_mm2:g}",
                                             current=f"{context.source.iac_max_a:g}"),
                   color=colors["dark"], weight="bold")
    return diagrams.save(figure, directory, "feeder_voltage_drop")


def system(parameters, context, study):
    return single_line.System(
        context.modules, context.module_power_w, context.strings, context.source.units, context.unit["pac_nom_kw"],
        study.breaker_a, context.rcd_ma, context.source.load_kw, parameters.nominal_voltage_v,
        context.earthing_system,
        None if study.ct_primary_a is None else f"{study.ct_primary_a:g}/{parameters.metering.ct_secondary_a:g}",
        context.connection == "zero-export" and study.ct_primary_a is not None, context.earthing_system != "IT", context.connection != "export")


def draw(parameters, context, study, directory):
    text = parameters.text["figure"]
    return [diagrams.flow(text["sequence"], directory, "ac_sequence"),
            single_line.draw(text["line"], system(parameters, context, study), directory, "ac_single_line"),
            _drop_curve(parameters, context, study, directory)]
