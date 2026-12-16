"""Embodied emissions, avoided emissions year by year and carbon payback. Pure functions."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Line:
    item: str
    basis: str
    units: float
    kg_co2e: float
    total_t: float
    source: str


@dataclass(frozen=True)
class Study:
    lines: tuple
    embodied_t: float
    per_kwp_kg: float
    lifetime_kwh: float
    intensity_g_kwh: float  # embodied emissions over the energy of the whole service life
    avoided_first_year_t: object  # None without a grid factor
    avoided_lifetime_t: object
    payback_years: object  # None without a grid factor or when not reached in the service life


def yearly_energy(lifetime_kwh, annual_pct, years):
    """Energy of each year: the lifetime energy of the yield, shared out by the annual degradation."""
    shape = [(1 - annual_pct / 100) ** n for n in range(years)]
    return [lifetime_kwh * k / sum(shape) for k in shape]


def payback(embodied_t, avoided_yearly_t):
    """Years until the avoided emissions equal the embodied ones, interpolated inside the year."""
    total = 0.0
    for n, year in enumerate(avoided_yearly_t):
        if year > 0 and total + year >= embodied_t:
            return n + (embodied_t - total) / year
        total += year
    return None


def run(parts, counts, lifetime_kwh, annual_pct, years, grid_kg_kwh):
    lines = tuple(Line(p.item, p.basis, counts[p.basis], p.kg_co2e, counts[p.basis] * p.kg_co2e / 1000, p.source)
                  for p in parts)
    embodied = sum(l.total_t for l in lines)
    energy = yearly_energy(lifetime_kwh, annual_pct, years)
    lifetime = sum(energy)
    avoided = None if grid_kg_kwh is None else [e * grid_kg_kwh / 1000 for e in energy]
    return Study(lines, embodied, 1000 * embodied / counts["kwp"], lifetime, 1e6 * embodied / lifetime,
                 None if avoided is None else avoided[0], None if avoided is None else sum(avoided),
                 None if avoided is None else payback(embodied, avoided))
