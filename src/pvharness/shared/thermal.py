"""Cell temperature by mounting: the Sandia array performance model (SAPM) coefficients per heat-loss set.

The coefficients live in ``thermal_sets.json`` with their source. A mounting that is not listed there has no default
set: the project names the set or gives its own coefficients.
"""
import math
from dataclasses import dataclass
from pathlib import Path

from pvharness.core.errors import ParameterError
from pvharness.core.storage import read_json

DATA = Path(__file__).with_name("thermal_sets.json")


@dataclass(frozen=True)
class Coefficients:
    a: float
    b: float
    dt_c: float
    source: str


def load():
    return read_json(DATA)


def default_set(mounting, data=None):
    """Set of a mounting, or None when it needs an explicit choice."""
    return (data or load())["mounting_sets"].get(mounting)


def coefficients(name, own=None, data=None):
    """Coefficients of a named set, or the ones the project gives (keys a, b, dt_c)."""
    if own:
        try:
            return Coefficients(float(own["a"]), float(own["b"]), float(own["dt_c"]), own.get("source", "project"))
        except (KeyError, TypeError, ValueError) as error:
            raise ParameterError("thermal_coefficients: a, b and dt_c are numbers and all of them are needed") from error
    sets = (data or load())["sapm"]
    if name not in sets:
        raise ParameterError(f"thermal_set: choose one of {', '.join(sorted(sets))}")
    item = sets[name]
    return Coefficients(item["a"], item["b"], item["dt_c"], item["source"])


def sapm_cell_c(coeffs, irradiance_w_m2, ambient_c, wind_m_s):
    """Cell temperature: back-surface temperature plus the drop through the module at the given irradiance."""
    back = irradiance_w_m2 * math.exp(coeffs.a + coeffs.b * wind_m_s) + ambient_c
    return back + irradiance_w_m2 / 1000 * coeffs.dt_c
