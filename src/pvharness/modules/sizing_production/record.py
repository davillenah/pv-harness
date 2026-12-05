"""Adapter: study -> calculation record (key names kept for external consumers of the legacy files)."""


def build(parameters, system, study):
    return dict(
        E0=study.energy, Ep=study.exceedance, acum=study.accumulated,
        auto={f"{w:g}": v for w, v in study.self_use.items()}, sig=study.sigma_pct, P_kWp=system.kwp,
        HSP=study.plane_yearly / 365, PR=study.pr, PR_bruto=study.pr_before_clipping, YF=study.specific_yield,
        E_anual=study.energy, E_antes_recorte=study.energy_before_clipping, E_mes=list(study.energy_months),
        PR_mes=list(study.pr_months), perdida_termica_anual=study.thermal_yearly_pct / 100,
        factor_capacidad=study.capacity_factor_pct, E_dia_prom=study.energy / 365, E_dia_critico=min(study.energy_day),
        E_dia_max=max(study.energy_day), P_efectiva=study.effective_ac_kw, P_efectiva_15=study.effective_boost_kw,
        perdidas=dict(fijas=[[parameters.text["loss_labels"][key], value] for key, value in study.fixed_losses],
                      termica=study.thermal_yearly_pct, recorte=system.clipping_pct))
