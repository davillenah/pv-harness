"""Design parameters of the module selection. See docs/design-parameters.md.

The candidates are the catalogue of the module-fit study: they arrive as published values when the study runs.
"""
from dataclasses import dataclass

from pvharness.core.errors import ParameterError
from pvharness.core.parameters import ParameterReader


@dataclass(frozen=True)
class Parameters:
    geometry: object  # the structure of the design basis, set when the study runs
    conditions: object  # the design conditions of the design basis, set when the study runs
    market: str
    candidates: tuple  # the catalogue of the module fit, set when the study runs
    score_matrix: dict  # empty when the project gives no score matrix: the selection does not need it
    text: dict


def _check_matrix(matrix):
    weights = matrix.get("weights", [])
    if not weights or any(not isinstance(w, (int, float)) or w <= 0 for w in weights):
        raise ParameterError("module-selection.score_matrix.weights: positive numbers are needed")
    for key, scores in matrix.get("scores", {}).items():
        if len(scores) != len(weights):
            raise ParameterError(f"module-selection.score_matrix.scores.{key}: one score per weight is needed")


def parse(raw):
    root = ParameterReader(raw, "module-selection")
    matrix = root.section("score_matrix").data if "score_matrix" in raw else {}
    if matrix:
        _check_matrix(matrix)
    return Parameters(None, None, root.text("market"), (), matrix, root.section("output_text").data)
