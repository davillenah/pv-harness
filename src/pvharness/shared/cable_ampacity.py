"""Ampacity of a photovoltaic cable from the stored tables of the standards (pure: the tables arrive as data).

The base values are those of a 120 C cable at its reference ambient; above it a factor of the same table applies, and
at or below it the factor is 1, as the table states. Nothing here reads a file: ``knowledge.cable_tables`` does.
"""
from dataclasses import dataclass

from pvharness.core.errors import ParameterError

INSTALLATIONS = ("free_air", "surface", "adjacent_surface")
CONDUCTOR_C = 120  # the maximum conductor temperature the stored base values belong to


@dataclass(frozen=True)
class CableTables:
    base_ambient_c: float
    base_a: dict  # installation -> {section mm2: ampacity A at the base ambient}
    factors: tuple  # ((ambient C, factor), ...) ascending; the first ambient is the base one


def temperature_factor(tables, ambient_c):
    """Factor for the ambient under the modules, interpolated between the rows of the table."""
    points = tables.factors
    if ambient_c <= points[0][0]:
        return points[0][1]
    for (low, f_low), (high, f_high) in zip(points, points[1:]):
        if ambient_c <= high:
            return f_low + (f_high - f_low) * (ambient_c - low) / (high - low)
    raise ParameterError(f"ambient {ambient_c} C is above the {points[-1][0]} C the cable table covers")


def base_ampacity(tables, installation, section):
    """Ampacity at the base ambient; a section or installation that the table lacks is an error, never a guess."""
    by_section = tables.base_a.get(installation)
    if by_section is None or section not in by_section:
        raise ParameterError(f"the cable table has no ampacity for {installation} at {section} mm2")
    return by_section[section]


INSULATIONS = ("PVC", "XLPE")
FEEDER_METHODS = ("B1", "B2", "C", "E", "F")  # reference methods of IEC 60364-5-52, by the first word of the column


@dataclass(frozen=True)
class FeederTables:
    """Copper cables with three loaded conductors, at 30 C ambient, for the feeders of the AC side."""
    base_a: dict  # (insulation, method) -> {section mm2: ampacity A}
    factors: dict  # insulation -> ((ambient C, factor), ...) ascending: only the ambients the table gives for it
    grouping: tuple  # ((circuits, factor), ...) for cables bunched together
    arrangements: dict = None  # arrangement -> ((circuits, factor), ...), IEC 60364-5-52 Table B.52.17 by column


def _interpolated(points, value, what):
    if not points or value < points[0][0] or value > points[-1][0]:
        raise ParameterError(f"{what} {value} is outside the range of the cable table")
    for (low, f_low), (high, f_high) in zip(points, points[1:]):
        if value <= high:
            return f_low + (f_high - f_low) * (value - low) / (high - low)
    return points[-1][1]


ARRANGEMENTS = ("bunched", "single_layer_surface", "perforated_tray", "ladder")


def _grouping(tables, circuits, arrangement):
    """The grouping factor of the column the arrangement names; beyond its last row a single layer has no further cut."""
    if circuits <= 1:
        return 1.0
    rows = tables.grouping if arrangement == "bunched" else (tables.arrangements or {}).get(arrangement)
    if rows is None:
        raise ParameterError(f"the cable table has no grouping column for {arrangement!r}")
    found = next((f for n, f in rows if n >= circuits), None)
    if found is None and arrangement != "bunched" and rows and circuits > rows[-1][0]:
        found = rows[-1][1]
    return found


def feeder_ampacity(tables, insulation, method, section, ambient_c, circuits=1, arrangement="bunched"):
    """Ampacity of a feeder cable: the table value at 30 C, times the ambient factor and the grouping factor.

    ``circuits`` is the number of circuits that run bunched in the same route; one circuit has no reduction.
    """
    base, ambient, grouping = feeder_ampacity_parts(tables, insulation, method, section, ambient_c, circuits, arrangement)
    return base * ambient * grouping


def feeder_ampacity_parts(tables, insulation, method, section, ambient_c, circuits=1, arrangement="bunched"):
    """(table value at 30 C, ambient factor, grouping factor): the three numbers whose product is the ampacity."""
    by_section = tables.base_a.get((insulation, method))
    if by_section is None or section not in by_section:
        raise ParameterError(f"the cable table has no ampacity for {insulation} method {method} at {section} mm2")
    grouping = _grouping(tables, circuits, arrangement)
    if grouping is None:
        raise ParameterError(f"the cable table has no grouping factor for {circuits} circuits")
    return by_section[section], _interpolated(tables.factors[insulation], ambient_c, "ambient"), grouping
