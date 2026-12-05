"""Adapter: study -> calculation record (key names kept for external consumers of the legacy files)."""


def _entry(evaluation):
    c = evaluation.configuration
    return {"inverter": c.inverter.model, "n_inv": c.units, "mods": evaluation.modules, "pdc": evaluation.dc_kwp,
            "pac": evaluation.ac_kw, "pdc_max": evaluation.dc_max_kw, "ratio": evaluation.ratio,
            "rec_1.0": evaluation.nominal.clipping_pct, "pdc_pico_1.0": evaluation.nominal.peak_dc_kw,
            "E_1.0": evaluation.nominal.energy_kwh, "rec_boost": evaluation.boosted.clipping_pct,
            "pdc_pico_boost": evaluation.boosted.peak_dc_kw, "E_boost": evaluation.boosted.energy_kwh}


def build(parameters, study):
    record = {key: _entry(e) for key, e in study.evaluations.items()}
    record.update(adoptada=study.adopted, eligible=study.eligible, k_dc=parameters.losses.dc_factor,
                  eff=study.chosen.configuration.inverter.value("efficiency_euro_pct") / 100,
                  irradiance_boost=parameters.losses.irradiance_boost,
                  string_plan=[list(i) for i in study.string_plan])
    return record
