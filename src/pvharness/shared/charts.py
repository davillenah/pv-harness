"""Charts used by more than one report."""
from pvharness.shared import diagrams


def monthly_energy(months, energy_kwh, labels, directory, name):
    """``labels`` holds the title and the energy axis label."""
    plt, colors = diagrams.pyplot(), diagrams.PALETTE
    figure, axis = plt.subplots(figsize=(9, 4))
    values = [v / 1000 for v in energy_kwh]
    axis.bar(months, values, color=colors["blue"], width=0.65)
    for index, value in enumerate(values):
        axis.text(index, value * 1.01, f"{value:.1f}", ha="center", fontsize=8)
    axis.set_ylabel(labels["energy"])
    axis.set_title(labels["title"], color=colors["dark"], weight="bold")
    return diagrams.save(figure, directory, name)


def zone_pressures(zones, pressure_kpa, suction_kpa, labels, directory, name):
    """Net design pressures per roof zone; suction is given as negative values.

    ``labels`` holds the legend texts ``down`` and ``suction`` and the ``pressure_axis``.
    """
    plt, colors = diagrams.pyplot(), diagrams.PALETTE
    figure, axis = plt.subplots(figsize=(7, 4))
    positions = range(len(zones))
    axis.bar([i - 0.2 for i in positions], pressure_kpa, 0.4, color=colors["blue"], label=labels["down"])
    axis.bar([i + 0.2 for i in positions], suction_kpa, 0.4, color=colors["warn"], label=labels["suction"])
    axis.set_xticks(list(positions), zones)
    axis.axhline(0, color=colors["slate"])
    axis.set_ylabel(labels["pressure_axis"])
    axis.legend(frameon=False)
    return diagrams.save(figure, directory, name)
