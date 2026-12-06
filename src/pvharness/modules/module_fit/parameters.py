"""Design parameters of the module fit: the catalogue of candidate modules. See docs/design-parameters.md."""
from dataclasses import dataclass

from pvharness.core.parameters import ParameterReader
from pvharness.shared import catalogue


@dataclass(frozen=True)
class Parameters:
    candidates: tuple


def parse(raw):
    return Parameters(catalogue.parse_candidates(ParameterReader(raw, "module-fit"), "module-fit"))
