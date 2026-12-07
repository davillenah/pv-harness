"""Net present value, internal rate of return, payback and levelised cost. Pure functions."""
from dataclasses import dataclass

RATE_BOUNDS = (-0.99, 10.0)
BISECTION_STEPS = 200


@dataclass(frozen=True)
class Plant:
    kwp: float
    energy_kwh: float
    first_year_pct: float
    annual_pct: float
    years: int
    curtailed_kwh: float = None  # energy an export limit cuts per year, when the project declares one


@dataclass(frozen=True)
class Indicators:
    npv: float
    irr: object
    payback_years: object
    lcoe: float


@dataclass(frozen=True)
class Study:
    yearly: tuple
    indicators: object

    @property
    def accumulated(self):
        return sum(self.yearly)


def production(plant):
    return tuple(plant.energy_kwh * (1 - (plant.first_year_pct + plant.annual_pct * (year - 1)) / 100)
                 for year in range(1, plant.years + 1))


def present_value(rate, flows):
    """``flows[0]`` is today; each later item is one year further."""
    return sum(flow / (1 + rate) ** year for year, flow in enumerate(flows))


def internal_rate(flows):
    """Rate that cancels the present value, or None when there is no sign change in the search range."""
    low, high = RATE_BOUNDS
    if present_value(low, flows) <= 0 or present_value(high, flows) >= 0:
        return None
    for _ in range(BISECTION_STEPS):
        middle = (low + high) / 2
        if present_value(middle, flows) > 0:
            low = middle
        else:
            high = middle
    return middle


def payback(flows):
    balance = 0.0
    for year, flow in enumerate(flows):
        balance += flow
        if year and balance >= 0:
            return year
    return None


def evaluate(parameters, yearly):
    flows = [-parameters.capex] + [
        energy * parameters.tariff * (1 + parameters.tariff_escalation) ** index - parameters.opex_annual
        for index, energy in enumerate(yearly)]
    rate = parameters.discount_rate
    costs = parameters.capex + present_value(rate, [0] + [parameters.opex_annual] * len(yearly))
    return Indicators(present_value(rate, flows), internal_rate(flows), payback(flows),
                      costs / present_value(rate, [0] + list(yearly)))


def run(parameters, plant):
    yearly = production(plant)
    return Study(yearly, None if parameters.missing else evaluate(parameters, yearly))
