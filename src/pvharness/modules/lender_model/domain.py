"""Sculpted debt sized on the cash flow available for debt service (CFADS) of the P50 and P90 cases. Pure functions.

Each year the debt service is the smaller of CFADS P90 / target DSCR P90 and CFADS P50 / target DSCR P50; the debt
is the present value of that service at the interest rate, capped by the largest gearing of the investment. A cap
scales the service down in proportion, so the coverage then exceeds its targets.
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class Money:
    capex: float
    opex_annual: float
    tariff: float
    tariff_escalation: float


@dataclass(frozen=True)
class Year:
    year: int
    energy_p50: float
    cfads_p50: float
    cfads_p90: float
    service: float

    @property
    def dscr_p50(self):
        return self.cfads_p50 / self.service if self.service > 0 else None

    @property
    def dscr_p90(self):
        return self.cfads_p90 / self.service if self.service > 0 else None


@dataclass(frozen=True)
class Study:
    years: tuple
    capacity: float  # debt the coverage targets allow
    debt: float
    capex: float
    p90_ratio: float

    @property
    def gearing(self):
        return self.debt / self.capex

    @property
    def limited_by_gearing(self):
        return self.debt < self.capacity - 1e-6

    def _ratios(self, case):
        return [r for r in (getattr(y, f"dscr_{case}") for y in self.years) if r is not None]

    def min_dscr(self, case):
        found = self._ratios(case)
        return min(found) if found else None

    def mean_dscr(self, case):
        found = self._ratios(case)
        return sum(found) / len(found) if found else None


def energies(first_year_kwh, first_year_pct, annual_pct, years):
    return [first_year_kwh * (1 - (first_year_pct + annual_pct * (year - 1)) / 100) for year in range(1, years + 1)]


def present_value(rate, flows):
    """``flows[0]`` falls at the end of the first year."""
    return sum(flow / (1 + rate) ** (year + 1) for year, flow in enumerate(flows))


def run(terms, money, first_year_kwh, p90_kwh, first_year_pct, annual_pct):
    ratio = p90_kwh / first_year_kwh
    rows = []
    for index, energy in enumerate(energies(first_year_kwh, first_year_pct, annual_pct, terms.tenor_years)):
        price = money.tariff * (1 + money.tariff_escalation) ** index
        cfads_p50 = energy * price - money.opex_annual
        cfads_p90 = energy * ratio * price - money.opex_annual
        service = max(0.0, min(cfads_p50 / terms.target_dscr_p50, cfads_p90 / terms.target_dscr_p90))
        rows.append((index + 1, energy, cfads_p50, cfads_p90, service))
    capacity = present_value(terms.interest_rate, [r[4] for r in rows])
    debt = min(capacity, terms.max_gearing * money.capex)
    scale = debt / capacity if capacity > 0 else 0.0
    years = tuple(Year(y, e, c50, c90, s * scale) for y, e, c50, c90, s in rows)
    return Study(years, capacity, debt, money.capex, ratio)
