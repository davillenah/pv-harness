"""Adapter: study -> calculation record."""


def build(parameters, context, study):
    return dict(length_m=parameters.feeder.length_m, section_mm2=study.cable.section_mm2, current_max_a=context.source.iac_max_a,
                current_nom_a=context.source.iac_nom_a, drop_max_v=study.drop_v, drop_max_pct=study.drop_pct,
                ac_loss_pct=study.loss_pct, breaker_a=study.breaker_a, main_breaker_a=study.main_breaker_a,
                ct_primary_a=study.ct_primary_a)
