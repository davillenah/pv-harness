"""Figures of the sky-cell shading method."""
from pvharness.modules.shading_wallace import domain, sky
from pvharness.shared import diagrams

BAND_COLORS = ("#e0f2fe", "#dbeafe", "#e0e7ff", "#ede9fe")


def _chart(parameters, site, study, directory):
    from matplotlib.patches import Polygon
    plt, colors = diagrams.pyplot(), diagrams.PALETTE
    text = parameters.text["figure"]
    cells = sky.Sky(site.latitude_deg, parameters.declinations)
    figure, axis = plt.subplots(figsize=(10, 5.2))
    for (band, column), outline in cells.outlines.items():
        axis.add_patch(Polygon(outline, closed=True, fc=BAND_COLORS[band], ec=colors["slate"], lw=0.6, alpha=0.9))
        x, y = outline.mean(axis=0)
        axis.text(x, y, "ABCD"[band] + str(column), ha="center", va="center", fontsize=6.2, color=colors["dark"])
    first_point = domain.row_point(site, study.groups[0][2])
    tallest = max(study.heights)
    for height, color in ((parameters.highlight_heights_m[0], "warn"), (tallest, "bad")):
        profile = sky.cylinder_profile(first_point, site.obstacles, height)
        axis.fill_between(sky.AZIMUTHS, 0, profile, color=colors[color], alpha=0.35,
                          label=text["profile"].format(height=f"{height:g}"))
    axis.set_xlim(-125, 125)
    axis.set_ylim(0, 85)
    axis.set_xlabel(text["azimuth"])
    axis.set_ylabel(text["elevation"])
    axis.legend(loc="upper right", fontsize=8, frameon=True)
    axis.set_title(text["chart_title"], color=colors["dark"], weight="bold")
    return diagrams.save(figure, directory, "w_abaco_perfil")


def _comparison(parameters, study, directory):
    plt, colors = diagrams.pyplot(), diagrams.PALETTE
    text = parameters.text["figure"]
    figure, axis = plt.subplots(figsize=(8.5, 4))
    positions = range(len(study.heights))
    for offset, color, label, values in (
            (-0.2, "blue", text["ray_tracing"], [r.ray_tracing_pct for r in study.heights.values()]),
            (0.2, "teal", text["cells"], [r.loss_pct for r in study.heights.values()])):
        axis.bar([i + offset for i in positions], values, 0.4, color=colors[color], label=label)
        for index, value in enumerate(values):
            axis.text(index + offset, value * 1.02, f"{value:.2f}", ha="center", fontsize=8)
    axis.set_xticks(list(positions), [f"{h:g} m" for h in study.heights])
    axis.set_xlabel(text["height"])
    axis.set_ylabel(text["loss"])
    axis.legend(frameon=False)
    axis.set_title(text["comparison_title"], color=colors["dark"], weight="bold")
    return diagrams.save(figure, directory, "w_comparacion_metodos")


def _groups(parameters, study, directory):
    plt, colors = diagrams.pyplot(), diagrams.PALETTE
    text = parameters.text["figure"]
    figure, axis = plt.subplots(figsize=(9, 3.8))
    numbers = range(1, len(study.groups) + 1)
    for height, color in zip(parameters.highlight_heights_m, ("warn", "bad")):
        axis.plot(numbers, study.heights[height].by_group, marker="o", color=colors[color], lw=2,
                  label=text["top"].format(height=f"{height:g}"))
    axis.set_xticks(list(numbers), [f"{a}–{b}" for a, b, _ in study.groups], fontsize=7)
    axis.set_xlabel(text["group"])
    axis.set_ylabel(text["loss_short"])
    axis.legend(frameon=False)
    axis.set_title(text["group_title"], color=colors["dark"], weight="bold")
    return diagrams.save(figure, directory, "w_perdida_por_grupo")


def draw(parameters, site, study, directory):
    return [diagrams.flow(parameters.text["figure"]["sequence"], directory, "w_secuencia_wallace"),
            _chart(parameters, site, study, directory), _comparison(parameters, study, directory),
            _groups(parameters, study, directory)]
