"""Design parameters of the sky-cell (Wallace) shading method. See docs/design-parameters.md."""
from dataclasses import dataclass, field

from pvharness.core.errors import ParameterError
from pvharness.core.parameters import ParameterReader

BANDS = 4
COLUMNS = 14


@dataclass(frozen=True)
class Table:
    """Share of the yearly irradiation of each sky cell, for one plane (azimuth positive towards East)."""

    tilt_deg: float
    azimuth_deg: float
    columns: dict

    @property
    def total(self):
        return sum(sum(row) for row in self.columns.values())


@dataclass(frozen=True)
class Validation:
    latitude_deg: float
    published_pct: float
    vertices: tuple
    table: Table


@dataclass(frozen=True)
class Parameters:
    declinations: tuple
    table: Table
    groups: int
    highlight_heights_m: tuple
    validation: Validation
    text: dict
    skies: dict = field(default_factory=dict)  # latitude -> Sky, filled by ``derive`` from the cache


def _table(reader, where):
    columns = {}
    for key, values in reader.section("columns").data.items():
        if len(values) != BANDS:
            raise ParameterError(f"{where}.columns.{key}: {BANDS} values expected")
        columns[int(key)] = tuple(float(v) for v in values)
    if sorted(columns) != list(range(1, COLUMNS + 1)):
        raise ParameterError(f"{where}.columns: columns 1 to {COLUMNS} expected")
    return Table(reader.number("tilt_deg", 0, 90), reader.number("azimuth_deg", -180, 180), columns)


def parse(raw):
    root = ParameterReader(raw, "shading-wallace")
    declinations = tuple(root.series("band_declinations_deg", BANDS + 1))
    if list(declinations) != sorted(declinations, reverse=True):
        raise ParameterError("shading-wallace.band_declinations_deg: must decrease")
    check = root.section("validation")
    validation = Validation(check.number("latitude_deg", -90, 90), check.number("published_pct", 0, 100),
                            tuple((float(a), float(e)) for a, e in check.raw("vertices")),
                            _table(check.section("table"), "shading-wallace.validation.table"))
    return Parameters(declinations, _table(root.section("reference_table"), "shading-wallace.reference_table"),
                      root.integer("module_groups", 1, 100), tuple(root.series("highlight_heights_m", 2)),
                      validation, root.section("output_text").data)
