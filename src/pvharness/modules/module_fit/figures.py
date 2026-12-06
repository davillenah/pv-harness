"""Chart of how many modules of every candidate fit in every orientation."""
from pvharness.core.formatting import number
from pvharness.modules.module_fit.presenter import words
from pvharness.shared import diagrams

FIGURE_NAME = "modules_fitted"
SERIES = ("blue", "teal", "sun", "slate")


def draw(parameters, results, directory):
    labels, colors = words()["figure"], diagrams.PALETTE
    plt = diagrams.pyplot()
    names = list(next(iter(results.fits.values())))
    keys = list(results.fits)
    figure, axis = plt.subplots(figsize=(max(6.0, 1.6 * len(keys) + 2), 4))
    width = 0.8 / len(names)
    for index, name in enumerate(names):
        positions = [k + (index - (len(names) - 1) / 2) * width for k in range(len(keys))]
        counts = [results.fits[key][name].count for key in keys]
        axis.bar(positions, counts, width, color=colors[SERIES[index % len(SERIES)]], label=name)
        for x, count in zip(positions, counts):
            axis.text(x, count, number(count, 0), ha="center", va="bottom", fontsize=8)
    axis.set_xticks(range(len(keys)), keys)
    axis.set_xlabel(labels["candidate_axis"])
    axis.set_ylabel(labels["count_axis"])
    axis.set_title(labels["title"], color=colors["dark"], weight="bold")
    axis.legend(frameon=False)
    return [diagrams.save(figure, directory, FIGURE_NAME)]
