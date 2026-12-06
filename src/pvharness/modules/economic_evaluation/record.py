"""Adapter: study -> calculation record."""


def build(plant, study):
    data = dict(dc_kwp=plant.kwp, first_year_kwh=plant.energy_kwh, accumulated_kwh=study.accumulated,
                costs_loaded=study.indicators is not None)
    if study.indicators is not None:
        i = study.indicators
        data.update(npv=i.npv, irr=i.irr, payback_years=i.payback_years, lcoe=i.lcoe)
    return data
