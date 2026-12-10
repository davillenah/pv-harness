"""Design parameters of the plane losses. See docs/design-parameters.md."""
from dataclasses import dataclass

from pvharness.core.parameters import ParameterReader


@dataclass(frozen=True)
class Parameters:
    incidence_b0: float
    min_cos_zenith: float
    obstacle_loss_pct: object  # declared by a survey or another study; None: not evaluated


def parse(raw):
    root = ParameterReader(raw, "energy-yield.site")
    declared = None if root.raw("obstacle_loss_pct", None) is None else root.number("obstacle_loss_pct", 0, 100)
    return Parameters(root.number("incidence_b0", 0, 0.5), root.number("min_cos_zenith", 0.001, 0.5), declared)
