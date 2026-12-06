"""Adapter: study -> calculation record."""


def build(parameters, system, study):
    return dict(
        energy_kwh=study.energy, exceedance_kwh=study.exceedance, accumulated_kwh=study.accumulated,
        self_use={f"{w:g}": v for w, v in study.self_use.items()}, sigma_pct=study.sigma_pct, dc_kwp=system.kwp,
        peak_sun_hours=study.plane_yearly / 365, performance_ratio=study.pr, performance_ratio_before_clipping=study.pr_before_clipping, specific_yield=study.specific_yield,
        annual_kwh=study.energy, energy_before_clipping_kwh=study.energy_before_clipping, monthly_kwh=list(study.energy_months),
        monthly_performance_ratio=list(study.pr_months), yearly_thermal_loss=study.thermal_yearly_pct / 100,
        capacity_factor_pct=study.capacity_factor_pct, mean_day_kwh=study.energy / 365, worst_day_kwh=min(study.energy_day),
        best_day_kwh=max(study.energy_day), effective_ac_kw=study.effective_ac_kw, effective_boost_kw=study.effective_boost_kw,
        losses=dict(fixed=[[parameters.text["loss_labels"][key], value] for key, value in study.fixed_losses],
                      thermal_pct=study.thermal_yearly_pct, clipping_pct=system.clipping_pct))
