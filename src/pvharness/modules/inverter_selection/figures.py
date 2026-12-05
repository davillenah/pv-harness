"""Figures of the inverter selection."""
from pvharness.modules.inverter_selection import domain
from pvharness.shared import diagrams, hourly

DECEMBER, JUNE = 11, 5


def _comparison(text, study, directory):
    plt, colors = diagrams.pyplot(), diagrams.PALETTE
    keys = list(study.evaluations)
    items = [study.evaluations[k] for k in keys]
    figure, axis = plt.subplots(figsize=(9, 4))
    series = ((-0.27, [e.dc_kwp for e in items], "blue", text["generator"]),
              (0.0, [e.dc_max_kw for e in items], "edge", text["dc_max"]),
              (0.27, [e.ac_kw for e in items], "teal", text["ac"]))
    for offset, values, color, label in series:
        axis.bar([i + offset for i in range(len(keys))], values, 0.27, color=colors[color], label=label)
        for index, value in enumerate(values):
            axis.text(index + offset, value + 1, f"{value:.0f}", ha="center", fontsize=8)
    axis.set_xticks(range(len(keys)))
    axis.set_xticklabels([text["tick"].format(id=k, units=e.configuration.units, modules=e.modules,
                                              power=f"{e.configuration.inverter.value('pac_nom_kw'):g}")
                          for k, e in zip(keys, items)], fontsize=9)
    axis.set_ylim(0, 1.25 * max(max(e.dc_max_kw, e.dc_kwp) for e in items))
    axis.legend(frameon=False, ncol=3, loc="upper left")
    axis.set_title(text["comparison_title"], color=colors["dark"], weight="bold")
    return diagrams.save(figure, directory, "comparacion_configuraciones")


def _daily_curve(parameters, context, study, directory):
    plt, colors = diagrams.pyplot(), diagrams.PALETTE
    text, chosen = parameters.text["figure"], study.chosen
    figure, axis = plt.subplots(figsize=(9, 4))
    for index, label, color in ((DECEMBER, text["december"], "sun"), (JUNE, text["june"], "blue")):
        month = context.months[index]
        day = hourly.mean_day(month, context.plane)
        power = domain.dc_power(day.irradiance, month["ta"], context.generator, chosen.modules, parameters.losses)
        axis.plot(12 + day.hour_angle / 15, power.clip(0), lw=2.5, color=colors[color], label=label)
    for level, label, color, style in ((chosen.ac_kw, text["ac_limit"], "bad", "--"),
                                       (chosen.dc_max_kw, text["dc_limit"], "slate", ":")):
        axis.axhline(level, color=colors[color], ls=style)
        axis.text(5.2, level + 1, label.format(value=f"{level:g}"), fontsize=8, color=colors[color])
    axis.set_ylim(0, 1.12 * chosen.dc_max_kw)
    axis.set_xlabel(text["hour"])
    axis.set_ylabel(text["power"])
    axis.legend(frameon=False, loc="center left")
    axis.set_title(text["curve_title"], color=colors["dark"], weight="bold")
    return diagrams.save(figure, directory, "curva_diaria_potencia")


def _hybrid(parameters, study, directory):
    text = parameters.text["figure"]
    unit = study.chosen.configuration.inverter
    figure, axis = diagrams.canvas(10, 4.2, 20, 8.5)
    diagrams.box(axis, 0.3, 5.3, 3.4, 1.9, text["pv"], text["pv_sub"].format(strings=len(study.string_plan[0])))
    diagrams.box(axis, 0.3, 1.2, 3.4, 1.9, text["battery"], text["battery_sub"].format(
        low=f"{unit.value('battery_min_v'):g}", high=f"{unit.value('battery_max_v'):g}"), "muted", "slate")
    diagrams.box(axis, 6.2, 2.8, 4.4, 3.8, text["inverter"], unit.model, "edge", "blue", 10.5)
    diagrams.box(axis, 13.4, 5.3, 3.6, 1.9, text["board"], parameters.grid["board"])
    diagrams.box(axis, 13.4, 1.2, 3.6, 1.9, text["utility"], text["utility_sub"], "grid", "slate")
    diagrams.arrow(axis, (3.7, 6.25), (6.2, 5.6), "blue")
    diagrams.arrow(axis, (3.7, 2.15), (6.2, 3.4), "slate", "--")
    diagrams.arrow(axis, (10.6, 5.6), (13.4, 6.25), "blue")
    diagrams.arrow(axis, (15.2, 3.1), (15.2, 5.3))
    axis.text(0.4, 0.4, text["future"], fontsize=8, color=diagrams.PALETTE["slate"])
    axis.text(15.4, 4.1, text["no_export"], fontsize=8, color=diagrams.PALETTE["bad"], va="center")
    return diagrams.save(figure, directory, "esquema_hibrido")


def draw(parameters, context, study, directory):
    text = parameters.text["figure"]
    return [diagrams.flow(text["sequence"], directory, "secuencia_inversores"),
            _comparison(text, study, directory), _daily_curve(parameters, context, study, directory),
            _hybrid(parameters, study, directory)]
