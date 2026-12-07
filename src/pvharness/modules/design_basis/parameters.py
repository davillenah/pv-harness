"""Design parameters of the design basis. See docs/design-parameters.md."""
from dataclasses import dataclass

from pvharness.core.parameters import ParameterReader
from pvharness.shared import basis

OPTIONAL_EXPORT = ("export_limit_kw", "export_response_s")  # the limit of the injection and how fast it acts


@dataclass(frozen=True)
class Parameters:
    geometry: object
    conditions: object
    country: object  # the data of the site and the load are optional: a study that needs them says so
    grid: object
    load: object
    text: dict


def grid_profile(reader):
    """The grid data as declared. The export limit and its response time are optional validated numbers: they are
    published only when declared (null counts as not declared)."""
    profile = {key: value for key, value in reader.data.items() if key not in OPTIONAL_EXPORT or value is not None}
    for key in OPTIONAL_EXPORT:
        if key in profile:
            reader.number(key, minimum=0)
    return profile


def parse(raw):
    root = ParameterReader(raw, "design-basis")
    return Parameters(basis.geometry(root.section("geometry")), basis.conditions(root.section("conditions")),
                      root.text("country") if root.raw("country", None) else None,
                      grid_profile(root.section("grid")) if root.raw("grid", None) else None,
                      basis.load(root.section("load")) if root.raw("load", None) else None,
                      root.raw("output_text", {}))
