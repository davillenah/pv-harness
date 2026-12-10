"""Figures of the production study."""
from pvharness.core.formatting import number
from pvharness.modules.energy_yield.production import wording
from pvharness.shared import charts, diagrams


def _losses(text, context, study, directory):
    plt, colors = diagrams.pyplot(), diagrams.PALETTE
    steps = list(study.fixed_losses) + [("thermal", study.thermal_yearly_pct),
                                        ("clipping", context.system.clipping_pct)]
    figure, axis = plt.subplots(figsize=(10, 4))
    level, labels = 100.0, [text["base"]]
    axis.bar(0, 100, color=colors["edge"])
    axis.text(0, 101, "100 %", ha="center", fontsize=8)
    for index, (key, loss) in enumerate(steps, start=1):
        after = level * (1 - loss / 100)
        axis.bar(index, level - after, bottom=after, color=colors["warn"])
        axis.text(index, level + 0.8, f"{'+' if loss < 0 else '−'}{number(abs(loss), 1)} %", ha="center", fontsize=8)
        level = after
        labels.append(text["short"][key])
    axis.bar(len(steps) + 1, level, color=colors["ok"])
    axis.text(len(steps) + 1, level + 3.0, f"PR = {number(level / 100, 3)}", ha="center", fontsize=9, weight="bold")
    axis.set_xticks(range(len(labels) + 1))
    axis.set_xticklabels(labels + [text["final"]], fontsize=8, rotation=30, ha="right")
    axis.set_ylim(min(70, level - 5), 106)
    axis.set_ylabel(text["potential"])
    axis.set_title(text["losses_title"], color=colors["dark"], weight="bold")
    return diagrams.save(figure, directory, "pr_losses")


def _not_calculated(name, directory):
    return diagrams.note(wording.words()["no_load"]["figure"], directory, name)


def _coverage(parameters, context, study, directory):
    if "load.profile" not in context.requirements:
        return _not_calculated("load_coverage", directory)
    plt, colors = diagrams.pyplot(), diagrams.PALETTE
    text, power = parameters.text["figure"], context.requirements["load.profile"]["power_kw"]
    hours = parameters.use.usage_hours
    figure, axis = plt.subplots(figsize=(9, 3.8))
    axis.bar([text["hours_per_day"].format(hours=f"{h:g}") for h in hours], [h * power * 365 / 1000 for h in hours],
             color=colors["edge"], label=text["demand"].format(power=f"{power:g}"))
    axis.axhline(study.energy / 1000, color=colors["ok"], lw=2.5,
                 label=text["production"].format(value=f"{study.energy / 1000:.0f}"))
    axis.set_ylabel(text["yearly"])
    axis.legend(frameon=False)
    axis.set_title(text["coverage_title"], color=colors["dark"], weight="bold")
    return diagrams.save(figure, directory, "load_coverage")


def _exceedance(text, study, directory):
    plt, colors = diagrams.pyplot(), diagrams.PALETTE
    values = [v / 1000 for v in study.exceedance.values()]
    figure, axis = plt.subplots(figsize=(8.5, 3.8))
    axis.bar(list(study.exceedance), values, color=[colors[c] for c in ("ok", "edge", "warn", "bad")][:len(values)])
    for index, value in enumerate(values):
        axis.text(index, value * 1.01, f"{value:.1f}", ha="center", fontsize=9)
    axis.set_ylabel(text["yearly"])
    axis.set_ylim(0, 1.12 * max(values))
    axis.set_title(text["exceedance_title"], color=colors["dark"], weight="bold")
    return diagrams.save(figure, directory, "exceedance_probabilities")


def _degradation(text, study, directory):
    plt, colors = diagrams.pyplot(), diagrams.PALETTE
    years = range(1, len(study.yearly) + 1)
    values = [v / 1000 for v in study.yearly]
    floor = 0.8 * min(values)
    figure, axis = plt.subplots(figsize=(9, 3.8))
    axis.plot(years, values, color=colors["blue"], lw=2.5)
    axis.fill_between(years, values, floor, color=colors["box"], alpha=0.5)
    axis.set_ylim(floor, 1.08 * max(values))
    axis.set_xlabel(text["year"])
    axis.set_ylabel(text["yearly"])
    axis.set_title(text["degradation_title"].format(years=len(study.yearly)), color=colors["dark"], weight="bold")
    return diagrams.save(figure, directory, "degradation")


def _self_use(text, study, directory):
    plt, colors = diagrams.pyplot(), diagrams.PALETTE
    figure, axis = plt.subplots(figsize=(8.5, 3.8))
    axis.plot(list(study.self_use), [v * 100 for v in study.self_use.values()], marker="o", color=colors["teal"],
              lw=2.5)
    axis.set_xlabel(text["hours"])
    axis.set_ylabel(text["used"])
    axis.set_ylim(0, 105)
    axis.set_title(text["used_title"], color=colors["dark"], weight="bold")
    return diagrams.save(figure, directory, "self_use")


def draw(parameters, context, study, directory):
    text = parameters.text["figure"]
    labels = dict(title=text["monthly_title"], energy=text["energy"])
    return [diagrams.flow(text["sequence"], directory, "production_sequence"),
            charts.monthly_energy(parameters.text["months"], study.energy_months, labels, directory,
                                  "monthly_production"),
            _losses(text, context, study, directory), _coverage(parameters, context, study, directory),
            _exceedance(text, study, directory), _degradation(text, study, directory),
            _self_use(text, study, directory) if "load.profile" in context.requirements
            else _not_calculated("self_use", directory)]
