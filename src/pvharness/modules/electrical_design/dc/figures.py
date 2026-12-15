"""Figures of the DC design."""
from pvharness.modules.electrical_design.dc import domain
from pvharness.shared import diagrams

STRING_COLORS = ("blue", "edge", "teal", "ok")


def _topology(text, context, study, directory):
    from matplotlib.patches import FancyBboxPatch, Rectangle
    plt, colors = diagrams.pyplot(), diagrams.PALETTE
    length, pitch, centre = context.site.structure_length_m, context.site.pitch_m, study.inverter_x_m
    figure, axis = plt.subplots(figsize=(11, 3.8))
    axis.axis("off")
    axis.set_xlim(-0.02 * length, 1.02 * length)
    axis.set_ylim(-9, 8)
    axis.add_patch(Rectangle((0, 3), length, 1.5, fc=colors["grid"], ec=colors["slate"]))
    box = 0.135 * length
    axis.add_patch(FancyBboxPatch((centre - box / 2, -8), box, 4.2, boxstyle="round,pad=0.02,rounding_size=0.4",
                                  fc=colors["box"], ec=colors["blue"], lw=1.6))
    axis.text(centre, -5.9, text["inverters_label"], ha="center", va="center", fontsize=9, weight="bold",
              color=colors["dark"])
    for index, s in enumerate(study.strings):
        start, end = (s.first - 1) * pitch, s.last * pitch
        axis.add_patch(Rectangle((start + 0.2, 3.2), end - start - 0.4, 1.1, lw=1, ec="white",
                                 fc=colors[STRING_COLORS[index % len(STRING_COLORS)]]))
        axis.text((start + end) / 2, 3.75, text["string_label"].format(id=s.id, n=s.modules), ha="center",
                  va="center", fontsize=7.5, color=colors["ink"], weight="bold")
        axis.plot([(start + end) / 2, (start + end) / 2, centre], [3.2, 0.5, -3.8], color=colors["slate"], lw=0.8,
                  ls="--")
    axis.text(length / 2, 7, text["topology_title"], ha="center", fontsize=10, weight="bold", color=colors["dark"])
    return diagrams.save(figure, directory, "string_topology")


def _window(text, context, study, directory):
    plt, colors = diagrams.pyplot(), diagrams.PALETTE
    module, inverter = context.site.module, context.site.inverter
    low, high = min(s.modules for s in study.strings), max(s.modules for s in study.strings)
    counts = list(range(max(1, study.limits.min_full_load - 3), study.limits.maximum + 7))
    figure, axis = plt.subplots(figsize=(9, 4.2))
    for value, color, label in ((module.voc_cold_v, "bad", text["voc"]), (module.vmp_cold_v, "blue", text["vmp_cold"]),
                                (module.vmp_hot_v, "teal", text["vmp_hot"])):
        axis.plot(counts, [n * value for n in counts], color=colors[color], lw=2, label=label)
    top = 1.15 * inverter.vdc_max_v
    axis.axhline(inverter.vdc_max_v, color=colors["bad"], ls="--")
    axis.text(counts[0], inverter.vdc_max_v + 10, text["vdc"].format(value=f"{inverter.vdc_max_v:g}"), fontsize=8,
              color=colors["bad"])
    axis.axhspan(inverter.mppt_min_v, inverter.mppt_max_v, color=colors["box"], alpha=0.5)
    axis.text(counts[0], 0.82 * inverter.mppt_max_v,
              text["mppt"].format(low=f"{inverter.mppt_min_v:g}", high=f"{inverter.mppt_max_v:g}"), fontsize=8,
              color=colors["dark"])
    axis.axhline(inverter.vfull_min_v, color=colors["slate"], ls=":")
    axis.text(counts[0], inverter.vfull_min_v - 40, text["full"].format(value=f"{inverter.vfull_min_v:g}"),
              fontsize=8, color=colors["slate"])
    axis.fill_betweenx([0, top], low, high, color=colors["ok"], alpha=0.25)
    axis.text((low + high) / 2, 0.92 * top, text["adopted"], ha="center", fontsize=8, color=colors["ok"])
    axis.set_xlabel(text["series"])
    axis.set_ylabel(text["voltage"])
    axis.set_ylim(0, top)
    axis.set_title(text["window_title"], color=colors["dark"], weight="bold")
    axis.legend(frameon=False, loc="upper left", bbox_to_anchor=(0.0, 0.88))
    return diagrams.save(figure, directory, "voltage_window")


def _drops(parameters, study, directory):
    plt, colors = diagrams.pyplot(), diagrams.PALETTE
    text, limit = parameters.text["figure"], parameters.cable.max_drop_pct
    section = domain.joined(study.sections, parameters.text["and_word"])
    values = [s.drops[s.section_mm2] for s in study.strings]
    figure, axis = plt.subplots(figsize=(9, 3.8))
    axis.bar([s.id for s in study.strings], values, color=[colors["ok" if v <= limit else "bad"] for v in values])
    axis.axhline(limit, color=colors["bad"], ls="--")
    axis.text(len(values) - 0.55, limit * 1.02, text["limit"].format(value=f"{limit:g}"), ha="right", fontsize=8,
              color=colors["bad"])
    for index, value in enumerate(values):
        axis.text(index, value + 0.02, f"{value:.2f}", ha="center", fontsize=8)
    axis.set_ylabel(text["drop"])
    axis.set_title(text["drop_title"].format(section=section), color=colors["dark"], weight="bold")
    return diagrams.save(figure, directory, "string_voltage_drop")


def draw(parameters, context, study, directory):
    text = parameters.text["figure"]
    return [diagrams.flow(text["sequence"], directory, "dc_sequence"), _topology(text, context, study, directory),
            _window(text, context, study, directory), _drops(parameters, study, directory)]
