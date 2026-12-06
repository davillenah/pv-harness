"""Adapter: study -> calculation record."""


def _entry(evaluation):
    c = evaluation.configuration
    return {"inverter": c.inverter.model, "inverters": c.units, "modules": evaluation.modules, "dc_kwp": evaluation.dc_kwp,
            "ac_kw": evaluation.ac_kw, "dc_max_kw": evaluation.dc_max_kw, "ratio": evaluation.ratio,
            "clipping_pct_nominal": evaluation.nominal.clipping_pct, "peak_dc_kw_nominal": evaluation.nominal.peak_dc_kw,
            "energy_kwh_nominal": evaluation.nominal.energy_kwh, "clipping_pct_boosted": evaluation.boosted.clipping_pct,
            "peak_dc_kw_boosted": evaluation.boosted.peak_dc_kw, "energy_kwh_boosted": evaluation.boosted.energy_kwh}


def build(parameters, study):
    record = {key: _entry(e) for key, e in study.evaluations.items()}
    record.update(adopted=study.adopted, eligible=study.eligible, dc_factor=parameters.losses.dc_factor,
                  efficiency=study.chosen.configuration.inverter.value("efficiency_euro_pct") / 100,
                  irradiance_boost=parameters.losses.irradiance_boost,
                  string_plan=[list(i) for i in study.string_plan])
    return record
