"""Figures of the study. matplotlib is imported lazily so that calculations do not need it."""
import re

import numpy as np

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
    return [_monthly(parameters, study, directory / "irradiacion_mensual.png", shown),
            _disc(parameters, study, directory / "disco_irradiacion_calculado.png", shown)]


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
