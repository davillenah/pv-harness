"""Design parameters of the design basis. See docs/design-parameters.md."""
from dataclasses import dataclass

from pvharness.core.parameters import ParameterReader
from pvharness.shared import basis


@dataclass(frozen=True)
class Parameters:
    geometry: object
    conditions: object
    country: object  # the data of the site and the load are optional: a study that needs them says so
    grid: object
    load: object
    text: dict


def parse(raw):
    root = ParameterReader(raw, "design-basis")
    return Parameters(basis.geometry(root.section("geometry")), basis.conditions(root.section("conditions")),
                      root.text("country") if root.raw("country", None) else None,
                      root.section("grid").data if root.raw("grid", None) else None,
                      basis.load(root.section("load")) if root.raw("load", None) else None,
                      root.raw("output_text", {}))
