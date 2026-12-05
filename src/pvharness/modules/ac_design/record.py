"""Adapter: study -> calculation record (key names kept for external consumers of the legacy files)."""


def build(parameters, context, study):
    return dict(L=parameters.feeder.length_m, seccion=study.cable.section_mm2, I_max=context.source.iac_max_a,
                I_nom=context.source.iac_nom_a, dv_max_V=study.drop_v, dv_max_pct=study.drop_pct,
                perd_ac_pct=study.loss_pct, breaker_a=study.breaker_a, main_breaker_a=study.main_breaker_a,
                ct_primary_a=study.ct_primary_a, max_earth_resistance_ohm=study.max_earth_resistance_ohm)
