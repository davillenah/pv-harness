"""Adiabatic heating of a conductor during a short circuit (IEC 60364-4-43, 434.5.2; IEC 60364-5-54 Annex A).

A conductor withstands a fault cleared within 5 s when the let-through energy of its protection does not exceed
k² S². The factor k follows from the material and from the initial and final temperatures of the insulation:

    k = sqrt(Qc (B + 20) / ρ20 · ln(1 + (θf − θi) / (B + θi)))

The constants and temperatures live in ``adiabatic_sets.json`` with their source (research R-082).
"""
import math
from functools import lru_cache
from pathlib import Path

from pvharness.core.errors import ParameterError
from pvharness.core.storage import read_json

DATA = Path(__file__).with_name("adiabatic_sets.json")
LARGE_SECTION_MM2 = 300  # above it the final temperature of PVC is lower (Table 43A)
MAX_DURATION_S = 5  # the adiabatic assumption holds up to this clearing time (434.5.2)


@lru_cache(maxsize=1)
def _sets():
    return read_json(DATA)


def materials():
    return tuple(_sets()["materials"])


def insulations():
    return tuple(_sets()["insulations"])


def temperatures(insulation, section_mm2):
    """Initial and final temperature, in °C, of a conductor with the given insulation."""
    found = _sets()["insulations"].get(insulation)
    if found is None:
        raise ParameterError(f"no adiabatic temperatures are stored for insulation {insulation!r}")
    final = found.get("final_above_300_mm2_c", found["final_c"]) if section_mm2 > LARGE_SECTION_MM2 else found["final_c"]
    return found["initial_c"], final


def k_factor(material, initial_c, final_c):
    """Factor k, in A·s^0.5/mm², of a conductor heated adiabatically from initial_c to final_c."""
    found = _sets()["materials"].get(material)
    if found is None:
        raise ParameterError(f"no adiabatic constants are stored for conductor material {material!r}")
    if final_c <= initial_c:
        raise ParameterError("the final temperature of a conductor must exceed its initial temperature")
    b = found["b_c"]
    return math.sqrt(found["qc_j_c_mm3"] * (b + 20) / found["rho20_ohm_mm"] * math.log(1 + (final_c - initial_c) / (b + initial_c)))


def resistivity_at(rho20, temperature_c, material):
    """Resistivity at the conductor temperature from its value at 20 °C: ρ_T = ρ20 (B + T) / (B + 20), the linear
    law of IEC 60228 with the reciprocal coefficient B of the material (copper 234.5, α20 = 1/(B + 20) = 0.00393/K)."""
    found = _sets()["materials"].get(material)
    if found is None:
        raise ParameterError(f"no constants are stored for conductor material {material!r}")
    b = found["b_c"]
    return rho20 * (b + temperature_c) / (b + 20)


def minimum_section(let_through_a2s, k):
    """Smallest cross-section, in mm², that withstands the let-through energy: S = √(I²t) / k."""
    return math.sqrt(let_through_a2s) / k


def source():
    return _sets()["source"]
