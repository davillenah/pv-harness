"""Plan view of the array: module row with its breaks, and cross section with the overhang."""
from pvharness.core.formatting import compact, number
from pvharness.shared import diagrams

FIGURE_NAME = "planta_campo_fv.png"
MODULE, STRUCTURE = "#1e3a8a", "#94a3b8"


def _positions(study, geometry):
    """Start of every module along the row, centred on the structure."""
    chosen = study.chosen
    result, allowance = chosen.layout, geometry.allowance
    per_segment = max(1, int((allowance.rail_segment_max_m + geometry.gap_m) / chosen.pitch_m + 1e-9))
    walkway_at = result.segments // 2
    x, starts = result.end_clearance_m, []
    for index in range(result.per_row):
        if index and index % per_segment == 0:
            walkway = result.walkways and index // per_segment == walkway_at
            extra = allowance.walkway_width_m if walkway else allowance.expansion_break_gap_m
            x += extra - geometry.gap_m
        starts.append(x)
        x += chosen.pitch_m
    return starts


def _sequence(parameters, context, directory):
    values = dict(length=compact(context.geometry.length_m), width=compact(context.geometry.width_m),
                  tilt=compact(context.tilt), azimuth=compact(context.azimuth), power=compact(context.module.pmax_w))
    steps = [(title, detail.format(**values)) for title, detail in parameters.text["figure"]["sequence"]]
    return diagrams.flow(steps, directory, "secuencia_implantacion")


def draw(parameters, context, study, directory):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    labels, geometry, result = parameters.text["figure"], context.geometry, study.chosen.layout
    fig, (plan, section) = plt.subplots(2, 1, figsize=(10, 4.6), gridspec_kw={"height_ratios": [1, 1.3]})
    plan.add_patch(plt.Rectangle((0, -geometry.width_m / 2), geometry.length_m, geometry.width_m, color=STRUCTURE))
    for start in _positions(study, geometry):
        plan.add_patch(plt.Rectangle((start, -result.projected_width_m / 2), result.along_m,
                                     result.projected_width_m, fc=MODULE, ec="white", lw=.3, alpha=.85))
    plan.set_xlim(-2, geometry.length_m + 2)
    plan.set_ylim(-3, 3)
    plan.set_title(labels["plan_title"].format(count=result.count, kwp=number(result.kwp),
                                               length=compact(geometry.length_m)), fontsize=10)
    plan.set_xlabel(labels["x_label"])
    section.add_patch(plt.Rectangle((-geometry.width_m / 2, -0.2), geometry.width_m, 0.12, color=STRUCTURE))
    half = result.projected_width_m / 2
    section.plot([-half, half], [0, study.high_edge_rise_m], color=MODULE, lw=5)
    section.set_aspect("equal")
    section.set_ylim(-0.4, study.high_edge_rise_m + 0.3)
    section.set_xlim(-max(half, geometry.width_m / 2) - 0.3, max(half, geometry.width_m / 2) + 0.3)
    section.set_title(labels["section_title"].format(overhang=number(result.overhang_m)), fontsize=10)
    section.set_yticks([])
    fig.tight_layout()
    path = directory / FIGURE_NAME
    fig.savefig(path, dpi=170, bbox_inches="tight")
    plt.close(fig)
    return [path, _sequence(parameters, context, directory)]
