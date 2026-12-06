"""Plan view of the array: module row with its breaks and cross section, or the areas the user defined."""
import math

from pvharness.core.formatting import compact, number
from pvharness.shared import diagrams
from pvharness.shared.geometry import SpacedLayout, row_depth_and_step, row_starts

FIGURE_NAME = "pv_field_plan.png"
MODULE, STRUCTURE = "#1e3a8a", "#94a3b8"


def _sequence(parameters, context, directory):
    values = dict(length=compact(context.geometry.length_m), width=compact(context.geometry.width_m),
                  tilt=compact(context.tilt), azimuth=compact(context.azimuth), power=compact(context.module.pmax_w))
    steps = [(title, detail.format(**values)) for title, detail in parameters.text["figure"]["sequence"]]
    return diagrams.flow(steps, directory, "layout_sequence")


def corners(placement, bearing_deg):
    """East and north of the four corners of a placed module, for the bearing of its rows."""
    bearing = math.radians(bearing_deg)
    along, across = (math.sin(bearing), math.cos(bearing)), (math.cos(bearing), -math.sin(bearing))
    half_along, half_across = placement["size_along_m"] / 2, placement["size_across_m"] / 2
    return [tuple(centre + a * half_along * along[i] + c * half_across * across[i]
                  for i, centre in enumerate((placement["east_m"], placement["north_m"])))
            for a, c in ((-1, -1), (1, -1), (1, 1), (-1, 1))]


def _areas_plan(areas, adopted, directory):
    """Plan of the modules where the user's areas put them, seen from above with north upwards."""
    plt = diagrams.pyplot()
    bearings = {a.id: a.row_bearing_deg for a in areas}
    figure, axis = plt.subplots(figsize=(10, 6))
    for placement in adopted.placements:
        axis.add_patch(plt.Polygon(corners(placement, bearings[placement["area"]]), fc=MODULE, ec="white", lw=.3))
    for zone in adopted.zones:
        own = [p for p in adopted.placements if p["area"] == zone.id]
        if own:
            axis.text(sum(p["east_m"] for p in own) / len(own), max(p["north_m"] for p in own) + 1.0, zone.name,
                      ha="center", fontsize=9)
    axis.autoscale_view()
    axis.set_aspect("equal")
    axis.set_axisbelow(True)
    axis.set_title(f"{adopted.count} · {number(adopted.kwp)} kWp", fontsize=10)
    axis.set_xlabel("E [m]")
    axis.set_ylabel("N [m]")
    path = directory / FIGURE_NAME
    figure.savefig(path, dpi=170, bbox_inches="tight")
    plt.close(figure)
    return path


def draw(parameters, context, study, directory, adopted=None):
    if adopted is not None and adopted.user_defined:
        return [_areas_plan(parameters.areas, adopted, directory), _sequence(parameters, context, directory)]
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    labels, geometry, result = parameters.text["figure"], context.geometry, study.chosen.layout
    fig, (plan, section) = plt.subplots(2, 1, figsize=(10, 4.6), gridspec_kw={"height_ratios": [1, 1.3]})
    plan.add_patch(plt.Rectangle((0, -geometry.width_m / 2), geometry.length_m, geometry.width_m, color=STRUCTURE))
    half = result.projected_width_m / 2
    bands = [(-half, result.projected_width_m)]
    if isinstance(result, SpacedLayout):
        depth, step = row_depth_and_step(result, geometry)
        bands = [(-half + row * step, depth) for row in range(result.rows)]
    for start in row_starts(result, geometry):
        for edge, depth in bands:
            plan.add_patch(plt.Rectangle((start, edge), result.along_m, depth, fc=MODULE, ec="white", lw=.3, alpha=.85))
    plan.set_xlim(-2, geometry.length_m + 2)
    reach = max(3, half + 1, geometry.width_m / 2 + 1)
    plan.set_ylim(-reach, reach)
    plan.set_title(labels["plan_title"].format(count=result.count, kwp=number(result.kwp),
                                               length=compact(geometry.length_m)), fontsize=10)
    plan.set_xlabel(labels["x_label"])
    section.add_patch(plt.Rectangle((-geometry.width_m / 2, -0.2), geometry.width_m, 0.12, color=STRUCTURE))
    for edge, depth in bands:
        section.plot([edge, edge + depth], [0, study.high_edge_rise_m], color=MODULE, lw=5)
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
