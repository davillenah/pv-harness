"""Figures of the yield memo as a whole: the monthly resource, the IEC 61724-1 yields and the shade between rows."""
from pvharness.core import formatting
from pvharness.modules.energy_yield import indicators
from pvharness.shared import diagrams


def resource(months, said, directory):
    plt, colors, text = diagrams.pyplot(), diagrams.PALETTE, said["figure"]
    rows = indicators.resource(months)
    x = range(len(rows))
    figure, axis = plt.subplots(figsize=(9, 4))
    width = 0.27
    for offset, key, color in ((-width, "ghi", "blue"), (0, "dhi", "slate"), (width, "poa", "sun")):
        axis.bar([i + offset for i in x], [getattr(r, f"{key}_kwh_m2") for r in rows], width, color=colors[color],
                 label=text[key])
    axis.set_ylabel(text["irradiation"])
    axis.set_xticks(list(x), [m[:3] for m in said["months"]])
    second = axis.twinx()
    second.plot(list(x), [r.ambient_c for r in rows], color=colors["bad"], marker="o", label=text["temperature"])
    second.set_ylabel(text["temperature"])
    second.grid(False)
    lines, labels = axis.get_legend_handles_labels()
    more, names = second.get_legend_handles_labels()
    axis.legend(lines + more, labels + names, fontsize=8, loc="upper center", bbox_to_anchor=(0.5, -0.12), ncol=4,
                frameon=False)
    axis.set_title(text["resource_title"], color=colors["dark"], weight="bold")
    return diagrams.save(figure, directory, "monthly_resource")


def yields(found, said, directory):
    plt, colors, text = diagrams.pyplot(), diagrams.PALETTE, said["figure"]
    months = found[:-1]
    x = range(len(months))
    figure, axis = plt.subplots(figsize=(9, 4))
    axis.bar([i - 0.2 for i in x], [m.reference_yield for m in months], 0.4, color=colors["sun"], label=text["yr"])
    axis.bar([i + 0.2 for i in x], [m.final_yield for m in months], 0.4, color=colors["blue"], label=text["yf"])
    axis.set_ylabel(text["yield"])
    axis.set_xticks(list(x), [m[:3] for m in said["months"]])
    second = axis.twinx()
    second.plot(list(x), [100 * m.performance_ratio for m in months], color=colors["ok"], marker="o", label="PR")
    second.set_ylabel(text["pr"])
    second.set_ylim(0, 100)
    second.grid(False)
    lines, labels = axis.get_legend_handles_labels()
    more, names = second.get_legend_handles_labels()
    axis.legend(lines + more, labels + names, fontsize=8, loc="upper center", bbox_to_anchor=(0.5, -0.12), ncol=3,
                frameon=False)
    axis.set_title(text["indicators_title"], color=colors["dark"], weight="bold")
    return diagrams.save(figure, directory, "performance_indicators")


def rows(field, said, directory):
    """Monthly loss by shade between rows; a note when there are no rows or the shade is not evaluated."""
    if field is None or field.monthly_pct is None:
        key = "rows_figure_absent" if field is None else "rows_figure_open"
        return diagrams.note(said[key], directory, "row_shading_loss")
    plt, colors, text = diagrams.pyplot(), diagrams.PALETTE, said["figure"]
    figure, axis = plt.subplots(figsize=(9, 3.6))
    x = range(len(field.monthly_pct))
    axis.set_axisbelow(True)
    axis.bar(list(x), field.monthly_pct, color=colors["slate"])
    for i, value in zip(x, field.monthly_pct):
        axis.text(i, value, formatting.number(value, 1), ha="center", va="bottom", fontsize=8)
    axis.set_xticks(list(x), [m[:3] for m in said["months"]])
    axis.set_ylabel(text["rows_axis"])
    axis.set_title(text["rows_title"], color=colors["dark"], weight="bold")
    return diagrams.save(figure, directory, "row_shading_loss")
