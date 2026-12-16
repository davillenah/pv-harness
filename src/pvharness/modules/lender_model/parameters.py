"""Validated terms of the debt. Every term is a project input with its source, never a default of the harness."""
from dataclasses import dataclass

from pvharness.core.errors import ParameterError
from pvharness.core.parameters import ParameterReader


@dataclass(frozen=True)
class Terms:
    interest_rate: float  # yearly, as a fraction
    tenor_years: int
    target_dscr_p50: float
    target_dscr_p90: float
    max_gearing: float  # largest share of the investment the lender finances, as a fraction
    source: str


def parse(raw):
    debt = ParameterReader(raw, "lender-model").section("debt")
    source = str(debt.raw("source", "")).strip()
    if not source:
        raise ParameterError("lender-model.debt.source: say where the terms of the debt come from")
    p50, p90 = debt.number("target_dscr_p50", 1, 5), debt.number("target_dscr_p90", 1, 5)
    if p90 > p50:
        raise ParameterError("lender-model.debt: the P90 coverage target is not above the P50 one")
    return Terms(debt.number("interest_rate", 0, 1), debt.integer("tenor_years", 1, 40), p50, p90,
                 debt.number("max_gearing", 0.01, 1), source)
