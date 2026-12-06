"""Drawing primitives shared by the figures of the plugins. Matplotlib is imported only when drawing."""
import math

PALETTE = dict(box="#dbeafe", edge="#93c5fd", blue="#3b82f6", dark="#1e3a8a", slate="#475569", grid="#e2e8f0",
               ok="#16a34a", warn="#f59e0b", bad="#dc2626", sun="#f59e0b", teal="#0d9488", ink="#0f172a",
               muted="#f1f5f9")
STYLE = {"font.family": "DejaVu Sans", "font.size": 10, "axes.edgecolor": PALETTE["slate"],
         "axes.labelcolor": PALETTE["ink"], "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
         "grid.color": PALETTE["grid"], "figure.facecolor": "white"}


def pyplot():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update(STYLE)
    return plt


def save(figure, directory, name):
    plt = pyplot()
    path = directory / f"{name}.png"
    figure.savefig(path, dpi=170, bbox_inches="tight", facecolor="white")
    plt.close(figure)
    return path


def note(text, directory, name):
    """A figure that only says why it has no data: the templates link every figure."""
    plt = pyplot()
    figure, axis = plt.subplots(figsize=(8.5, 2.2))
    axis.axis("off")
    axis.text(0.5, 0.5, text, ha="center", va="center", color=PALETTE["dark"])
    return save(figure, directory, name)


def canvas(width, height, x_max, y_max):
    """Empty drawing area without axes."""
    figure, axis = pyplot().subplots(figsize=(width, height))
    axis.axis("off")
    axis.set_xlim(0, x_max)
    axis.set_ylim(0, y_max)
    return figure, axis


def box(axis, x, y, width, height, title, subtitle="", fill="box", edge="edge", size=9):
    from matplotlib.patches import FancyBboxPatch
    axis.add_patch(FancyBboxPatch((x, y), width, height, boxstyle="round,pad=0.02,rounding_size=0.12",
                                  fc=PALETTE[fill], ec=PALETTE[edge], lw=1.4))
    axis.text(x + width / 2, y + height / 2 + (0.13 if subtitle else 0), title, ha="center", va="center",
              fontsize=size, weight="bold", color=PALETTE["dark"])
    if subtitle:
        axis.text(x + width / 2, y + height / 2 - 0.2, subtitle, ha="center", va="center", fontsize=size - 1.5,
                  color=PALETTE["slate"])


def arrow(axis, start, end, color="slate", style="-", width=1.6):
    from matplotlib.patches import FancyArrowPatch
    axis.add_patch(FancyArrowPatch(start, end, arrowstyle="-|>", mutation_scale=12, color=PALETTE[color], lw=width,
                                   linestyle=style))


def flow(steps, directory, name, columns=3):
    """Calculation sequence: numbered boxes joined by arrows, in rows read as a serpentine."""
    from matplotlib.patches import Circle, FancyBboxPatch
    columns = min(columns, len(steps))
    rows = math.ceil(len(steps) / columns)
    figure, axis = canvas(11, 1.8 * rows + 0.4, columns * 3.0, rows * 2.0)
    places = []
    for index, (title, subtitle) in enumerate(steps):
        row, column = divmod(index, columns)
        column = column if row % 2 == 0 else columns - 1 - column
        x, y = column * 3.0 + 0.2, (rows - 1 - row) * 2.0 + 0.3
        places.append((x, y))
        axis.add_patch(FancyBboxPatch((x, y), 2.6, 1.4, boxstyle="round,pad=0.02,rounding_size=0.18",
                                      fc=PALETTE["box"], ec=PALETTE["edge"], lw=1.5))
        axis.add_patch(Circle((x + 0.28, y + 1.15), 0.2, fc=PALETTE["blue"], ec="none"))
        axis.text(x + 0.28, y + 1.15, str(index + 1), color="white", ha="center", va="center", fontsize=9,
                  weight="bold")
        axis.text(x + 1.45, y + 0.95, title, ha="center", va="center", fontsize=9.5, weight="bold",
                  color=PALETTE["dark"])
        axis.text(x + 1.3, y + 0.38, subtitle, ha="center", va="center", fontsize=8, color=PALETTE["slate"])
    for (x1, y1), (x2, y2) in zip(places, places[1:]):
        if abs(y1 - y2) < 1e-6:
            if x2 > x1:
                start, end = (x1 + 2.6, y1 + 0.7), (x2, y2 + 0.7)
            else:
                start, end = (x1, y1 + 0.7), (x2 + 2.6, y2 + 0.7)
        else:
            start, end = (x1 + 1.3, y1), (x2 + 1.3, y2 + 1.4)
        arrow(axis, start, end, "blue", width=1.8)
    return save(figure, directory, name)
