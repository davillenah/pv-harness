"""Figures of the shading study."""
import math
from pathlib import Path

import numpy as np

from pvharness.core import language
from pvharness.core.storage import read_json
from pvharness.modules.shading import domain
from pvharness.shared import diagrams, solar_geometry

BLUE, AMBER, SLATE = "#1e3a8a", "#d97706", "#64748b"


def _save(plt, figure, directory, name):
    figure.tight_layout()
    path = directory / f"{name}.png"
    figure.savefig(path, dpi=170, bbox_inches="tight")
    plt.close(figure)
    return path


def _trajectory(latitude, declination):
    points = []
    for hour in range(-120, 121, 3):
        east, north, up = solar_geometry.sun_components(latitude, declination, hour)
        if up > 0:
            points.append((math.degrees(math.atan2(east, north)) % 360, math.degrees(math.asin(up))))
    return sorted(points)


def draw(parameters, inputs, study, directory):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    text, site = parameters.text["figure"], inputs.site
    heights = [r.height_m for r in study.heights.values()]
    losses = [r.loss_pct for r in study.heights.values()]
    paths = []
    figure, axis = plt.subplots(figsize=(6, 5))
    for declination, label in ((23.45, text["june"]), (0, text["equinox"]), (-23.45, text["december"])):
        azimuth, elevation = zip(*_trajectory(site.latitude, declination))
        axis.plot(azimuth, elevation, ".", ms=3, label=label)
    for obstacle in parameters.obstacles:
        centre = math.degrees(math.atan2(obstacle.x_m, obstacle.y_m))
        half = math.degrees(math.asin(min(1, obstacle.radius_m / math.hypot(obstacle.x_m, obstacle.y_m))))
        axis.axvspan((centre - half) % 360, (centre - half) % 360 + 2 * half, color=SLATE, alpha=.2)
    axis.set_xlabel(text["azimuth"])
    axis.set_ylabel(text["elevation"])
    axis.set_xlim(0, 360)
    axis.legend(frameon=False)
    paths.append(_save(plt, figure, directory, "sun_path"))
    figure, axis = plt.subplots(figsize=(7, 4))
    axis.plot(heights, losses, "o-", color=BLUE)
    axis.set_xlabel(text["height"])
    axis.set_ylabel(text["loss"])
    paths.append(_save(plt, figure, directory, "loss_vs_height"))
    figure, axis = plt.subplots(figsize=(7, 3.6))
    upper = study.heights[parameters.estimated_heights_m[1]].loss_pct
    axis.bar([text["rows"], text["obstacles"], text["incidence"]], [0, upper, study.incidence_pct],
             color=[SLATE, AMBER, BLUE])
    axis.set_ylabel(text["loss"])
    paths.append(_save(plt, figure, directory, "loss_summary"))
    paths.append(diagrams.flow(text["sequence"], directory, "shading_sequence"))
    paths.append(horizon_polar(parameters, site, text, directory))
    return paths


def horizon_polar(parameters, site, text, directory):
    """Polar sun path seen from the generator: zenith at the centre, horizon at the rim, North up and azimuth
    clockwise; the sectors hidden by the obstacles at the design height are shaded up to their elevation."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    said = read_json(Path(__file__).with_name(f"words.{language.current()}.json"))
    figure = plt.figure(figsize=(6.2, 6.2))
    axis = figure.add_subplot(projection="polar")
    axis.set_theta_zero_location("N")
    axis.set_theta_direction(-1)
    for declination, label in ((23.45, text["june"]), (0, text["equinox"]), (-23.45, text["december"])):
        hour_angles = np.linspace(-180, 180, 721)
        east, north, up = solar_geometry.sun_components(site.latitude, declination, hour_angles)
        up = np.where(up > 0, up, np.nan)  # in hour order, so that no chord joins the ends of the day
        axis.plot(np.arctan2(east, north), 90 - np.degrees(np.arcsin(up)), lw=1.4, label=label)
    horizon = domain.obstacle_horizon(parameters.obstacles, domain.module_positions(site), parameters.design_height_m)
    for index, sector in enumerate(horizon):
        theta = np.radians(np.linspace(sector.azimuth_deg - sector.half_width_deg,
                                       sector.azimuth_deg + sector.half_width_deg, 30))
        axis.fill_between(theta, 90 - sector.elevation_deg, 90, color=SLATE, alpha=.45,
                          label=said["polar_obstacles"] if index == 0 else None)
    axis.set_rlim(0, 90)
    axis.set_rticks([30, 60, 90], ["60°", "30°", "0°"])
    axis.set_rlabel_position(200)
    axis.set_title(said["polar_title"].format(height=f"{parameters.design_height_m:g}"), fontsize=9)
    axis.legend(frameon=False, fontsize=8, loc="upper right", bbox_to_anchor=(1.18, 1.08))
    return _save(plt, figure, directory, "horizon_polar")
