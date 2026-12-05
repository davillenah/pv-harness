"""Figures of the compliance study."""
from pvharness.shared import diagrams

COLORS = {"pass": "ok", "conditional": "warn", "pending": "bad", "information": "slate", "fail": "dark"}


def _donut(parameters, study, directory):
    plt, colors = diagrams.pyplot(), diagrams.PALETTE
    text = parameters.text
    shown = {state: count for state, count in study.counts.items() if count}
    figure, axis = plt.subplots(figsize=(7, 4.2))
    wedges, _ = axis.pie(list(shown.values()), colors=[colors[COLORS[s]] for s in shown], startangle=90,
                         counterclock=False, wedgeprops=dict(width=0.38, edgecolor="white"))
    axis.text(0, 0, text["donut_center"].format(total=len(study.rows)), ha="center", va="center", fontsize=12,
              weight="bold", color=colors["dark"])
    axis.legend(wedges, [f"{text['states'][s]}: {c}" for s, c in shown.items()], frameon=False, loc="center left",
                bbox_to_anchor=(1.0, 0.5))
    axis.set_title(text["donut_title"], color=colors["dark"], weight="bold")
    return diagrams.save(figure, directory, "estado_cumplimiento")


def draw(parameters, study, directory):
    return [diagrams.flow(parameters.sequence, directory, "secuencia_normativa"),
            _donut(parameters, study, directory)]
