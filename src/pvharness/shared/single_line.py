"""Simplified single-line diagram of the grid-parallel, zero-export system."""
from dataclasses import dataclass

from pvharness.shared import diagrams


@dataclass(frozen=True)
class System:
    modules: int
    module_power_w: float
    strings: int
    inverters: int
    inverter_power_kw: float
    breaker_a: float
    rcd_ma: float
    load_kw: float
    voltage_v: float
    earthing: str
    ct_ratio: object  # None: no meter at the service entrance
    zero_export: bool = True
    residual_current: bool = True  # an IT arrangement draws none
    battery: bool = True  # a plant that exports and declares no storage shows none


def draw(text, system, directory, name):
    from matplotlib.patches import Circle
    colors = diagrams.PALETTE
    rows = max(system.inverters, 2)
    figure, axis = diagrams.canvas(11, 5.4, 22, 11)
    levels = [9.15 - 3.1 * i * (2 / rows) for i in range(system.inverters)]
    height = min(1.7, 3.4 / rows)
    diagrams.box(axis, 0.3, 8.3, 3.4, 1.7, text["generator"], text["generator_sub"].format(
        modules=system.modules, power=f"{system.module_power_w:g}", strings=system.strings))
    axis.text(2.0, 7.3, text["dc"], fontsize=8, color=colors["blue"])
    for index, level in enumerate(levels):
        diagrams.box(axis, 4.7, level - height / 2, 3.6, height, text["inverter"].format(index=index + 1),
                     text["inverter_sub"].format(power=f"{system.inverter_power_kw:g}"))
        diagrams.box(axis, 9.6, level - height / 2, 2.6, height, text["breaker"].format(breaker=f"{system.breaker_a:g}"),
                     text["rcd"].format(rcd=f"{system.rcd_ma:g}") if system.residual_current else "", "muted", "warn", 8.5)
        if index == 0:
            diagrams.arrow(axis, (3.7, level), (4.7, level), "blue")
        else:
            diagrams.arrow(axis, (2.0, 8.3), (2.0, level))
            diagrams.arrow(axis, (2.0, level), (4.7, level), "blue")
        diagrams.arrow(axis, (8.3, level), (9.6, level))
        axis.plot([12.2, 13.2], [level, level], color=colors["ink"], lw=1.8)
    bottom = min(3.0, levels[-1])
    axis.plot([13.2, 13.2], [bottom, 9.2], color=colors["ink"], lw=4)
    axis.text(12.9, bottom - 0.9, text["bus"], ha="right", fontsize=8.5, color=colors["ink"])
    diagrams.box(axis, 15.2, 7.0, 3.0, 1.6, text["load"], text["load_sub"].format(power=f"{system.load_kw:g}"), "muted",
                 "ok")
    diagrams.arrow(axis, (13.2, 7.8), (15.2, 7.8))
    if system.battery:
        diagrams.box(axis, 15.2, 4.1, 3.0, 1.6, text["battery"], text["battery_sub"], "muted", "slate")
        diagrams.arrow(axis, (13.2, 4.9), (15.2, 4.9), "slate", "--")
    diagrams.box(axis, 18.9, 0.5, 2.8, 1.5, text["utility"], text["utility_sub"].format(
        voltage=f"{system.voltage_v:g}", earthing=system.earthing), "grid", "slate")
    axis.plot([13.2, 13.2], [bottom, 1.25], color=colors["ink"], lw=2)
    axis.plot([13.2, 18.9], [1.25, 1.25], color=colors["ink"], lw=2)
    if system.ct_ratio is not None:
        axis.add_patch(Circle((14.3, 1.25), 0.3, fc="white", ec=colors["bad"], lw=2))
        axis.text(14.8, 0.35, text["ct"].format(ct=system.ct_ratio), ha="center", fontsize=8.5, color=colors["bad"])
    if system.zero_export:
        diagrams.box(axis, 16.4, 9.0, 5.4, 1.4, text["relay"], text["relay_sub"], "muted", "bad", 8.5)
        axis.plot([14.3, 14.3, 16.4], [1.55, 9.7, 9.7], color=colors["bad"], lw=1, ls=":")
    axis.text(0.3, 0.05, text["title"], fontsize=10, weight="bold", color=colors["dark"])
    return diagrams.save(figure, directory, name)
