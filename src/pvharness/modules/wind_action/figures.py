"""Figures of the wind study."""
from pvharness.core.formatting import compact, number
from pvharness.modules.wind_action import domain
from pvharness.shared import charts, diagrams

BLUE, AMBER, SLATE = "#1e3a8a", "#d97706", "#64748b"


def _save(plt, figure, directory, name):
    figure.tight_layout()
    path = directory / f"{name}.png"
    figure.savefig(path, dpi=170, bbox_inches="tight")
    plt.close(figure)
    return path


def draw(parameters, inputs, study, directory):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    text, zones = parameters.text["figure"], study.zones
    names = list(zones)
    paths = []
    paths.append(charts.zone_pressures([parameters.text["zones"][z] for z in names],
                                       [zones[z].down_kpa for z in names],
                                       [zones[z].envelope_kpa for z in names], text, directory,
                                       "presiones_zonas"))
    figure, axis = plt.subplots(figsize=(7, 2.6))
    values = [study.dead_load_kn, study.uplift_kn]
    axis.barh([text["weight"], text["uplift"]], values, color=[SLATE, AMBER])
    for index, value in enumerate(values):
        axis.text(value, index, f" {number(value, 0)} kN", va="center")
    axis.set_xlim(0, max(values) * 1.2)
    axis.set_xlabel(text["force_axis"])
    paths.append(_save(plt, figure, directory, "levantamiento_vs_peso"))
    figure, axis = plt.subplots(figsize=(7, 4))
    checked = [z for z in names if z != domain.FASTENER]
    axis.bar([parameters.text["zones"][z] for z in checked], [-zones[z].envelope_kpa for z in checked], color=BLUE)
    if study.capacity.rear_kpa is not None:
        axis.axhline(study.capacity.rear_kpa, color=AMBER, lw=2, label=text["capacity"])
        axis.legend(frameon=False)
    axis.set_ylabel(text["suction_axis"])
    paths.append(_save(plt, figure, directory, "capacidad_vs_succion"))
    paths.append(_section(plt, parameters, inputs, directory))
    speed = compact(parameters.climate.speed_m_s)
    steps = [(title, detail.format(speed=speed)) for title, detail in text["sequence"]]
    paths.append(diagrams.flow(steps, directory, "secuencia_viento"))
    return paths


def _section(plt, parameters, inputs, directory):
    import math

    array, text = inputs.array, parameters.text["figure"]
    half, rise = array.projected_width_m / 2, array.chord_m * math.sin(math.radians(array.tilt))
    figure, axis = plt.subplots(figsize=(7, 3.6))
    axis.add_patch(plt.Rectangle((-inputs.width_m / 2, -0.25), inputs.width_m, 0.15, color=SLATE))
    axis.plot([-half, half], [0, rise], color=BLUE, lw=5)
    for share in (0.2, 0.5, 0.8):
        x, y = -half + 2 * half * share, rise * share
        axis.annotate("", xy=(x - 0.12, y + 0.65), xytext=(x, y + 0.08),
                      arrowprops=dict(arrowstyle="->", color=AMBER, lw=2))
    axis.text(0, rise + 0.85, text["suction"], ha="center", color=AMBER)
    axis.text(0, -0.55, text["structure"].format(height=number(parameters.structure_height_m, 1)), ha="center")
    axis.set_xlim(-half - 0.6, half + 0.6)
    axis.set_ylim(-0.75, rise + 1.1)
    axis.set_aspect("equal")
    axis.axis("off")
    return _save(plt, figure, directory, "seccion_viento")
