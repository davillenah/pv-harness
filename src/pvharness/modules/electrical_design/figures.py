"""Figure of the integrated memo as a whole: how much of each verified limit the design takes."""
import textwrap

from pvharness.shared import diagrams


def utilisation(checks, words, directory):
    """Horizontal bars of the share of each limit taken by the design, with the limit at 100 %."""
    plt, colors = diagrams.pyplot(), diagrams.PALETTE
    shown = [c for c in checks if c.use is not None]
    text = words["chart"]
    labels = [textwrap.fill(f"{words['stages'][c.stage]}: {words['checks'][c.item]}", 48) for c in shown]
    values = [100 * c.use for c in shown]
    figure, axis = plt.subplots(figsize=(9, 0.55 * len(shown) + 1.6))
    positions = range(len(shown))[::-1]
    axis.barh(list(positions), values, color=[colors["ok" if v <= 100 else "bad"] for v in values])
    axis.axvline(100, color=colors["bad"], ls="--")
    for y, value in zip(positions, values):
        axis.text(value + 1, y, f"{value:.0f} %", va="center", fontsize=8)
    axis.set_yticks(list(positions), labels, fontsize=8)
    axis.set_xlim(0, max(110, max(values, default=0) + 15))
    axis.set_xlabel(text["axis"])
    axis.set_title(text["title"], color=colors["dark"], weight="bold")
    return diagrams.save(figure, directory, "limit_utilisation")
