"""Performance indicators of IEC 61724-1 and the monthly solar resource, from the published monthly data.

Pure functions: the reference yield $Y_r = H_{POA} / G_{STC}$ (with $G_{STC}$ = 1 kW/m², kWh/kWp equals the
plane irradiation in kWh/m²), the final yield $Y_f = E / P_{STC}$ and the performance ratio $PR = Y_f / Y_r$.
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class Month:
    poa_kwh_m2: float  # irradiation on the plane in the month
    reference_yield: float  # Yr, kWh/kWp
    final_yield: float  # Yf, kWh/kWp
    performance_ratio: float  # Yf / Yr


@dataclass(frozen=True)
class Resource:
    ghi_kwh_m2: float  # global horizontal irradiation in the month
    dhi_kwh_m2: float  # diffuse horizontal irradiation in the month
    poa_kwh_m2: float  # irradiation on the plane of the array in the month
    ambient_c: float  # mean ambient temperature


def resource(months):
    """Monthly totals from the mean daily values of the solar study (H, Hd and HT in kWh/m² per day)."""
    return tuple(Resource(m["H"] * m["days"], m["Hd"] * m["days"], m["HT"] * m["days"], m["ta"]) for m in months)


def transposition_gain_pct(months):
    """Gain (or loss) of the irradiation on the plane against the horizontal one, over the year."""
    horizontal = sum(m["H"] * m["days"] for m in months)
    return (sum(m["HT"] * m["days"] for m in months) / horizontal - 1) * 100


def monthly(months, energy_kwh, kwp):
    """Yr, Yf and PR of each month and of the year (the last item)."""
    found = []
    for m, energy in zip(months, energy_kwh):
        reference = m["HT"] * m["days"]
        found.append(Month(reference, reference, energy / kwp, energy / kwp / reference))
    reference, final = sum(m.reference_yield for m in found), sum(energy_kwh) / kwp
    return tuple(found) + (Month(reference, reference, final, final / reference),)
