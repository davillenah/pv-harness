"""Physical fit of the candidates on the structure. Pure functions: no files, no formatting.

Nothing is selected here: every candidate is laid out in every orientation and the measures are reported.
"""
from dataclasses import asdict

from pvharness.core.errors import ParameterError
from pvharness.shared.geometry import layout
from pvharness.shared.orientation import ORIENTATIONS

SPACED_MOUNTINGS = ("flat-roof", "ground")  # tilted rows on a horizontal surface


def require_row_spacing(geometry, mounting):
    """Tilted rows on a horizontal surface cannot be placed without a spacing rule."""
    if not geometry.spacing and mounting in SPACED_MOUNTINGS:
        raise ParameterError(f"module-fit.geometry.row_spacing: required for {mounting}")


def fit_candidate(candidate, geometry, tilt_deg, orientations=ORIENTATIONS):
    """Layout of one candidate in every orientation, by orientation name."""
    return {o.name: layout(candidate, o, geometry, tilt_deg) for o in orientations}


def fit_all(candidates, geometry, tilt_deg, orientations=ORIENTATIONS):
    """Layouts of every candidate: identifier -> orientation name -> layout."""
    return {c.id: fit_candidate(c, geometry, tilt_deg, orientations) for c in candidates}


def to_data(fits):
    """The layouts as the plain values that are published."""
    return {key: {name: asdict(item) for name, item in layouts.items()} for key, layouts in fits.items()}


def totals(fits):
    """Candidates, combinations of candidate and orientation, and how many of them are admissible."""
    items = [item for layouts in fits.values() for item in layouts.values()]
    return len(fits), len(items), sum(1 for item in items if item.admissible)
