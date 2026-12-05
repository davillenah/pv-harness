"""Adapter: study -> calculation record (legacy key names)."""


def build(plant, study):
    data = dict(P_kWp=plant.kwp, E_anio1=plant.energy_kwh, E_25=study.accumulated,
                economia_cargada=study.indicators is not None)
    if study.indicators is not None:
        i = study.indicators
        data.update(VAN=i.npv, TIR=i.irr, payback=i.payback_years, LCOE=i.lcoe)
    return data
