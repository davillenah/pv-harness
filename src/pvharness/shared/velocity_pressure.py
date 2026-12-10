"""Velocity pressure of CIRSOC 102-2025: qz = 0.613 · Kz · Kzt · Kd · Ke · V² in N/m², V in m/s (equation 1.13-1).

Kz = 2.41 · (z / zg)^(2/α) for 5 m ≤ z ≤ zg, and the value at 5 m below it (table 1.13-1, constants of table 1.9-1);
Ke = exp(−0.000119 · zg) with zg the ground altitude in m (table 1.12-1). The constants are kept with their source in
``velocity_pressure_sets.json``.
"""
import math
from functools import lru_cache
from pathlib import Path

from pvharness.core.errors import ParameterError
from pvharness.core.storage import read_json

DATA = Path(__file__).with_name("velocity_pressure_sets.json")


@lru_cache(maxsize=1)
def sets():
    return read_json(DATA)


def exposures():
    return tuple(sets()["exposure"])


def exposure_coefficient(exposure, height_m):
    """Kz at the height z (m) for the exposure category B, C or D."""
    data = sets()
    if exposure not in data["exposure"]:
        raise ParameterError(f"exposure {exposure!r}: one of {', '.join(exposures())}")
    constants = data["exposure"][exposure]
    z = min(max(height_m, data["kz_min_height_m"]), constants["zg_m"])
    return data["kz_constant"] * (z / constants["zg_m"]) ** (2 / constants["alpha"])


def elevation_factor(altitude_m):
    """Ke for the ground altitude above sea level."""
    return math.exp(-sets()["altitude_decay_per_m"] * altitude_m)


def velocity_pressure(speed_m_s, kz, kzt, kd, ke):
    """qz in N/m²."""
    return sets()["air_constant"] * kz * kzt * kd * ke * speed_m_s ** 2


def source():
    return sets()["source"]
