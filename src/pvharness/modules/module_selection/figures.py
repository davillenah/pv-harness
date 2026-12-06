"""Cross section of both orientations of the selected module."""
import math

from pvharness.core.formatting import compact, number
from pvharness.shared.geometry import SpacedLayout

FIGURE_NAME = "mounting_configurations.png"
FITS, DOES_NOT_FIT, STRUCTURE = "#1e3a8a", "#dc2626", "#94a3b8"


def draw(parameters, tilt_deg, selection, directory):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    candidate = next(c for c in parameters.candidates if c.id == selection.selected)
    layouts = selection.evaluations[candidate.id].layouts
    geometry, labels = parameters.geometry, parameters.text["figure"]
    span = max(geometry.width_m, max(v.projected_width_m for v in layouts.values())) / 2 + 0.2
    slope = math.tan(math.radians(tilt_deg))
    fig, axes = plt.subplots(1, len(layouts), figsize=(5 * len(layouts), 3.2), sharey=True, squeeze=False)
    for ax, (name, item) in zip(axes[0], layouts.items()):
        _panel(plt, ax, item, geometry, slope, labels)
        ax.set_title(labels["panel_title"].format(configuration=name, count=item.count, kwp=number(item.kwp)),
                     fontsize=9)
        ax.set_xlim(-span, span)
        ax.set_ylim(-0.45, 0.35 + candidate.length_m * slope)
    fig.suptitle(labels["title"].format(module=f"{candidate.brand} {candidate.model}"), fontsize=10)
    fig.tight_layout()
    path = directory / FIGURE_NAME
    fig.savefig(path, dpi=170, bbox_inches="tight")
    plt.close(fig)
    return [path]


def _panel(plt, ax, item, geometry, slope, labels):
    width, gap = geometry.width_m, geometry.gap_m
    ax.add_patch(plt.Rectangle((-width / 2, -0.12), width, 0.12, color=STRUCTURE))
    start = -item.projected_width_m / 2
    single = item.rows <= 1
    step = item.projected_width_m if single else (item.projected_width_m + gap) / item.rows
    spaced = isinstance(item, SpacedLayout)
    depth = item.row_depth_m if spaced else (step if single else step - gap)
    step = item.row_step_m if spaced else step
    for row in range(max(item.rows, 1)):
        x0 = start + row * step
        x1 = x0 + depth
        base = 0.15 if spaced else 0.15 + (x0 - start) * slope  # spaced rows start again from the surface
        ax.plot([x0, x1], [base, base + depth * slope],
                color=FITS if item.admissible else DOES_NOT_FIT, lw=5)
    ax.text(0, -0.32, labels["structure_label"].format(width=compact(width)), ha="center", fontsize=8)
    ax.set_aspect("equal")
    ax.set_xlabel(labels["x_label"])
    ax.set_yticks([])
