"""Rotation of the tracker through the hours of the design days."""
FIGURE_NAME = "tracker_rotation.png"
COLORS = {"winter": "#1e3a8a", "equinox": "#0f766e", "summer": "#b45309"}


def draw(results, labels, directory):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(7, 3.6))
    for day, (_, rotations) in results.days.items():
        if rotations:
            ax.plot([r.hour for r in rotations], [r.applied_deg for r in rotations], marker="o", ms=3,
                    color=COLORS[day], label=labels["days"][day])
    ax.axhline(0, color="#94a3b8", lw=0.8)
    ax.set_xlabel(labels["figure"]["x_label"])
    ax.set_ylabel(labels["figure"]["y_label"])
    ax.set_title(labels["figure"]["title"], fontsize=10)
    ax.legend(fontsize=8)
    ax.grid(alpha=0.3)
    fig.tight_layout()
    path = directory / FIGURE_NAME
    fig.savefig(path, dpi=170, bbox_inches="tight")
    plt.close(fig)
    return [path]
