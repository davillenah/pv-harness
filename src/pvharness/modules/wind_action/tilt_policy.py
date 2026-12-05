"""Specification of an admissible tilt, used to propose a change of the earlier design decision.

A tilt is only changed when both limits are known: the module capacity and the uplift the existing
structure admits. With a missing limit nothing is proposed.
"""
from pvharness.core.feedback import Proposal
from pvharness.modules.wind_action import domain

TILT_MODULE, TILT_PATH = "solar-resource", "array.tilt"


def is_admissible(parameters, array, qh, tilt):
    zones = domain.zone_pressures(parameters, qh, tilt)
    capacity = domain.capacity_check(parameters, array, zones)
    uplift = -zones["G"].envelope_kpa * array.total_area_m2
    return capacity.all_ok and uplift <= parameters.max_structure_uplift_kn


def admissible_tilts(parameters, array, qh):
    if parameters.max_structure_uplift_kn is None:
        return None
    candidates = sorted(set(parameters.coefficients) | {float(array.tilt)})
    return [t for t in candidates if is_admissible(parameters, array, qh, t)]


def proposals(parameters, array, qh, optimum_tilt):
    """Move to the tabulated admissible tilt closest to the energy optimum."""
    tabulated = [t for t in (admissible_tilts(parameters, array, qh) or []) if t in parameters.coefficients]
    if not tabulated:
        return []
    target = min(tabulated, key=lambda t: (abs(t - optimum_tilt), t))
    if abs(target - optimum_tilt) >= abs(array.tilt - optimum_tilt) and is_admissible(parameters, array, qh,
                                                                                     array.tilt):
        return []
    reason = f"wind study: {target:g} deg is admissible and closest to the energy optimum of {optimum_tilt:g} deg"
    return [Proposal(TILT_MODULE, TILT_PATH, target, reason)]
