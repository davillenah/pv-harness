"""Figures of the shading study."""
import math

from pvharness.shared import diagrams

BLUE, AMBER, SLATE = "#1e3a8a", "#d97706", "#64748b"


def _save(plt, figure, directory, name):
    figure.tight_layout()
    path = directory / f"{name}.png"
    figure.savefig(path, dpi=170, bbox_inches="tight")
    plt.close(figure)
    return path


def _trajectory(latitude, declination):
    phi, delta = math.radians(latitude), math.radians(declination)
    points = []
    for hour in range(-120, 121, 3):
        omega = math.radians(hour)
        up = math.sin(phi) * math.sin(delta) + math.cos(phi) * math.cos(delta) * math.cos(omega)
        if up > 0:
            north = math.sin(delta) * math.cos(phi) - math.cos(delta) * math.sin(phi) * math.cos(omega)
            east = -math.cos(delta) * math.sin(omega)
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
    paths.append(_save(plt, figure, directory, "trayectoria_solar"))
    figure, axis = plt.subplots(figsize=(7, 4))
    axis.plot(heights, losses, "o-", color=BLUE)
    axis.set_xlabel(text["height"])
    axis.set_ylabel(text["loss"])
    paths.append(_save(plt, figure, directory, "perdida_vs_altura"))
    figure, axis = plt.subplots(figsize=(7, 3.6))
    upper = study.heights[parameters.estimated_heights_m[1]].loss_pct
    axis.bar([text["rows"], text["obstacles"], text["incidence"]], [0, upper, study.incidence_pct],
             color=[SLATE, AMBER, BLUE])
    axis.set_ylabel(text["loss"])
    paths.append(_save(plt, figure, directory, "resumen_perdidas"))
    paths.append(diagrams.flow(text["sequence"], directory, "secuencia_sombras"))
    return paths
