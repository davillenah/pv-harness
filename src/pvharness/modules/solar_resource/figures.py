"""Figures of the study. matplotlib is imported lazily so that calculations do not need it."""
import re
from pathlib import Path

import numpy as np

from pvharness.core import language
from pvharness.core.storage import read_json
from pvharness.modules.solar_resource.domain import sunset_angle
from pvharness.shared.solar_geometry import declination, sun_components

PLACEHOLDER = re.compile(r"\{(source|tilt|azimuth|percent)\}")
DPI = 170


def _fill(text, values):
    return PLACEHOLDER.sub(lambda m: values[m.group(1)], text)


def _pyplot():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    return plt


def draw(parameters, study, directory):
    shown = dict(source=parameters.meteo["source"], tilt=f"{parameters.plane.tilt:.0f}",
                 azimuth=f"{parameters.plane.azimuth:.0f}")
    labels = read_json(Path(__file__).parent / f"words.{language.current()}.json")["figure"]
    return [_monthly(parameters, study, directory / "monthly_irradiation.png", shown),
            _disc(parameters, study, directory / "irradiation_disc.png", shown),
            _azimuth(parameters.plane.azimuth, directory / "azimuth_plane.png", labels),
            _sequence(directory / "solar_sequence.png", labels),
            _sun_path(parameters, directory / "sun_path_chart.png", labels)]


def _sun_positions(latitude, day_number, hour_angles):
    """Altitude and azimuth (from North, clockwise) of the sun, in degrees, at the given hour angles of one day."""
    east, north, up = sun_components(latitude, declination(day_number), hour_angles)
    return np.degrees(np.arcsin(np.clip(up, -1, 1))), np.degrees(np.arctan2(east, north)) % 360


def _sun_path(parameters, path, labels):
    """Sun path chart: altitude against azimuth on the mean day of each month, with lines of equal solar hour.
    The horizontal axis is centred on the direction of the equator, so that no path is cut in two."""
    plt = _pyplot()
    latitude, centre = parameters.latitude, parameters.equator_azimuth
    shift = lambda azimuth: (np.asarray(azimuth) - centre + 180) % 360 - 180
    names, days = parameters.text["month_short"], parameters.method.mean_day_numbers
    fig, ax = plt.subplots(figsize=(7.6, 4.6))
    colours = plt.get_cmap("viridis")(np.linspace(0, 1, len(days)))
    for name, day, colour in zip(names, days, colours):
        ws = sunset_angle(latitude, declination(day))
        altitude, azimuth = _sun_positions(latitude, day, np.linspace(-ws, ws, 181))
        ax.plot(shift(azimuth), altitude, color=colour, lw=1.2, label=name)
    for hour in range(4, 21):
        altitude, azimuth = zip(*[_sun_positions(latitude, day, np.array([15.0 * (hour - 12)])) for day in days])
        altitude, azimuth = np.concatenate(altitude), np.concatenate(azimuth)
        visible = altitude > 0
        if visible.sum() > 1:
            order = np.argsort(shift(azimuth[visible]))
            ax.plot(shift(azimuth[visible])[order], altitude[visible][order], ":", color="0.45", lw=.8)
            top = np.argmax(altitude[visible])
            ax.annotate(labels["sun_path_hour"].format(hour=hour), (shift(azimuth[visible])[top], altitude[visible][top]),
                        fontsize=7, color="0.3", ha="center", va="bottom")
    ax.axvline(shift(parameters.plane.azimuth), color="k", lw=1, ls="--", label=labels["sun_path_plane"])
    ticks = np.arange(-180, 181, 30)
    ax.set_xticks(ticks, [f"{(t + centre) % 360:.0f}" for t in ticks])
    ax.set_xlim(-180, 180)
    ax.set_ylim(0, 90)
    ax.set_xlabel(labels["sun_path_x"])
    ax.set_ylabel(labels["sun_path_y"])
    ax.set_title(labels["sun_path_title"], fontsize=9)
    ax.grid(alpha=.3)
    ax.legend(fontsize=7, ncol=7, loc="upper center", bbox_to_anchor=(0.5, -0.14), frameon=False)
    fig.tight_layout()
    fig.savefig(path, dpi=DPI)
    plt.close(fig)
    return path


def _azimuth(azimuth_deg, path, labels):
    """Compass with the geographic North and the direction the plane faces, measured clockwise from the North."""
    plt = _pyplot()
    from matplotlib.patches import Arc, Rectangle
    fig, ax = plt.subplots(figsize=(5.2, 5.2))
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_xlim(-1.45, 1.45)
    ax.set_ylim(-1.35, 1.5)
    ax.add_patch(plt.Circle((0, 0), 1.0, fill=False, ec="#94a3b8", lw=1.2))
    heading = np.radians(azimuth_deg)
    facing = np.array([np.sin(heading), np.cos(heading)])
    ax.annotate("", xy=(0, 1.18), xytext=(0, 0), arrowprops=dict(arrowstyle="-|>", color="#1e3a8a", lw=2.2))
    ax.annotate("", xy=tuple(facing * 1.18), xytext=(0, 0), arrowprops=dict(arrowstyle="-|>", color="#d9822b", lw=2.6))
    for text, (x, y) in ((labels["north"], (0, 1.32)), (labels["east"], (1.2, 0)), (labels["south"], (0, -1.2)),
                         (labels["west"], (-1.2, 0))):
        ax.text(x, y, text, ha="center", va="center", fontsize=13, fontweight="bold", color="#0f172a")
    start, end = sorted((90.0, 90.0 - azimuth_deg))
    ax.add_patch(Arc((0, 0), 0.7, 0.7, theta1=start, theta2=end, color="#475569", lw=1.6))
    middle = np.radians(90.0 - azimuth_deg / 2)
    ax.text(0.7 * np.cos(middle), 0.7 * np.sin(middle), labels["azimuth_label"].format(azimuth=f"{azimuth_deg:.0f}"),
            ha="center", va="center", fontsize=11, color="#475569",
            zorder=5, bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none"))
    plane = Rectangle((-0.42, -0.04), 0.84, 0.08, fc="#3b82f6", ec="#1e3a8a", lw=1.0,
                      transform=matplotlib_transform(ax, -azimuth_deg))
    ax.add_patch(plane)
    ax.text(-0.08, -0.3, labels["plane_label"], ha="right", va="center", fontsize=10, color="#1e3a8a")
    ax.set_title(labels["azimuth_title"], fontsize=11, pad=8)
    fig.tight_layout()
    fig.savefig(path, dpi=DPI)
    plt.close(fig)
    return path


def matplotlib_transform(ax, angle_deg):
    from matplotlib.transforms import Affine2D
    return Affine2D().rotate_deg_around(0, 0, angle_deg) + ax.transData


def _sequence(path, labels):
    """The four stages of the calculation, drawn from the wording of the report."""
    plt = _pyplot()
    from matplotlib.patches import FancyBboxPatch
    stages = labels["sequence_stages"]
    colours = ("#a9bddb", "#a9bddb", "#8ecfcb", "#8ecfcb")
    fig, ax = plt.subplots(figsize=(10, 6.2))
    ax.axis("off")
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    height, gap = 20.0, 6.67
    for index, (title, steps) in enumerate(stages):
        top = 100 - index * (height + gap)
        ax.add_patch(FancyBboxPatch((2, top - height), 96, height, boxstyle="round,pad=0.4,rounding_size=2.5",
                                    fc=colours[index], ec="none"))
        ax.text(50, top - 4.2, title, ha="center", va="center", fontsize=11, fontweight="bold", color="#1e293b")
        width = 96 / len(steps) - 2
        for position, step in enumerate(steps):
            left = 3 + position * (96 / len(steps))
            ax.add_patch(FancyBboxPatch((left, top - height + 2.5), width, 8.5,
                                        boxstyle="round,pad=0.3,rounding_size=2", fc="white", ec="#64748b", lw=1))
            ax.text(left + width / 2, top - height + 6.75, step, ha="center", va="center", fontsize=8.6,
                    color="#0f172a")
        if index < len(stages) - 1:
            ax.annotate("", xy=(50, top - height - gap + 0.8), xytext=(50, top - height - 0.4),
                        arrowprops=dict(arrowstyle="-|>", color="#475569", lw=1.6))
    fig.savefig(path, dpi=DPI, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return path


def _monthly(parameters, study, path, shown):
    plt = _pyplot()
    labels = parameters.text["monthly_figure"]
    fig, ax = plt.subplots(figsize=(9, 4.2))
    x = np.arange(12)
    ax.bar(x - 0.2, parameters.ghi, 0.4, label=_fill(labels["horizontal_label"], shown), color="#9aa5b1")
    ax.bar(x + 0.2, [m.plane.total for m in study.months], 0.4, label=_fill(labels["poa_label"], shown),
           color="#d9822b")
    ax.set_xticks(x)
    ax.set_xticklabels(parameters.text["month_short"])
    ax.set_ylabel(labels["y_label"])
    ax.grid(axis="y", alpha=.3)
    ax.set_title(labels["title"])
    ax.legend(frameon=False)
    fig.tight_layout()
    fig.savefig(path, dpi=DPI)
    plt.close(fig)
    return path


def _disc(parameters, study, path, shown):
    plt = _pyplot()
    rad = np.radians
    labels, best = parameters.text["disc_figure"], study.optimum
    values = dict(shown, percent=f"{study.annual.poa_daily / best.grid.max() * 100:.1f}")
    fig = plt.figure(figsize=(6.6, 6.0))
    ax = fig.add_subplot(111, projection="polar")
    ax.set_theta_zero_location("N")
    ax.set_theta_direction(-1)
    theta, radius = np.meshgrid(rad(np.append(best.azimuths, 360)), best.tilts)
    percent = np.hstack([best.grid, best.grid[:, :1]]) / best.grid.max() * 100
    levels = np.arange(25, 101, 5)
    contour = ax.contourf(theta, radius, percent, levels=levels, cmap="turbo")
    ax.contour(theta, radius, percent, levels=levels, colors="w", linewidths=.5)
    point = (rad(parameters.plane.azimuth), parameters.plane.tilt)
    ax.plot(*point, "k*", ms=13, mfc="w")
    ax.annotate(_fill(labels["adopted_label"], values), point, (rad(60), 62),
                arrowprops=dict(arrowstyle="-", color="k"), fontsize=9, bbox=dict(fc="w", ec="k", lw=.5))
    ax.set_rlim(0, 90)
    ax.set_rticks([20, 40, 60, 80])
    ax.set_rlabel_position(135)
    ax.set_xticks(rad(np.arange(0, 360, 30)))
    fig.colorbar(contour, pad=.1, shrink=.8).set_label(labels["colorbar_label"])
    ax.set_title(labels["title"], fontsize=9)
    fig.tight_layout()
    fig.savefig(path, dpi=DPI)
    plt.close(fig)
    return path
