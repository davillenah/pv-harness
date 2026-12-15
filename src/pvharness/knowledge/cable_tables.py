"""Reads the cable tables of ``knowledge/standards/pv-cables`` into the pure structure the DC design uses."""
from pathlib import Path

from pvharness.core.errors import KnowledgeError
from pvharness.knowledge.standards import Standards
from pvharness.shared.cable_ampacity import INSTALLATIONS, INSULATIONS, CableTables, FeederTables

STANDARDS = Path(__file__).resolve().parents[3] / "knowledge" / "standards"
COLUMNS = {"free_air": "single cable free in air", "surface": "single cable on surface",
           "adjacent_surface": "two cables adjacent on surface"}
BASE_AMBIENT_C = 60.0  # the ambient of the stored table, in its own title


def load(standards=None):
    standards = standards or Standards(STANDARDS)
    grid = standards.table("pv-cables", "ampacity-120c-at-60c")["grids"][0]
    missing = [name for name in COLUMNS.values() if name not in grid["columns"]]
    if missing:
        raise KnowledgeError(f"pv-cables ampacity-120c-at-60c: no column {missing[0]!r}")
    base = {key: {row[0]: row[grid["columns"].index(COLUMNS[key])] for row in grid["rows"]} for key in INSTALLATIONS}
    factors = standards.table("pv-cables", "temperature-factors-120c")["grids"][0]["rows"]
    return CableTables(BASE_AMBIENT_C, base, tuple(sorted((float(a), float(f)) for a, f in factors)))


def load_feeder(standards=None):
    """Feeder tables of ``iec-60364-5-52``: ampacity by insulation, method and section, ambient and grouping."""
    standards = standards or Standards(STANDARDS)
    ampacity = standards.table("iec-60364-5-52", "ampacity-copper-3-loaded")["grids"]
    base = {}
    for grid in ampacity:
        insulation = next((i for i in INSULATIONS if grid["name"].startswith(i)), None)
        if insulation is None:
            raise KnowledgeError(f"iec-60364-5-52 ampacity-copper-3-loaded: unknown insulation in {grid['name']!r}")
        for index, column in enumerate(grid["columns"][1:], start=1):
            base[(insulation, column.split()[0])] = {row[0]: row[index] for row in grid["rows"] if row[index] is not None}
    air = standards.table("iec-60364-5-52", "temperature-factors-air")["grids"][0]["rows"]
    factors = {name: tuple((float(row[0]), float(row[column])) for row in air if row[column] is not None)
               for name, column in (("PVC", 1), ("XLPE", 2))}
    grouping = standards.table("iec-60364-5-52", "grouping-factors")["grids"][0]["rows"]
    columns = {"single_layer_surface": 2, "perforated_tray": 3, "ladder": 4}
    arrangements = {name: tuple((row[0], row[column]) for row in grouping if row[column] is not None)
                    for name, column in columns.items()}
    return FeederTables(base, factors, tuple((row[0], row[1]) for row in grouping), arrangements)


def load_sun_factor(standards=None):
    """Additional factor of a cable in direct sunlight, from ``aea-90364-7-771`` (771.16.2.3.2)."""
    standards = standards or Standards(STANDARDS)
    rows = standards.table("aea-90364-7-771", "sun-and-parallel-factors")["grids"][0]["rows"]
    value = dict((name, v) for name, v in rows).get("sun_factor")
    if not isinstance(value, (int, float)) or not 0 < value <= 1:
        raise KnowledgeError("aea-90364-7-771 sun-and-parallel-factors: no valid sun_factor")
    return float(value)
