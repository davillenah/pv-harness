"""Adapter: study -> calculation record with the keys of the legacy memo."""


def build(parameters, study):
    heights = {f"{h:g}": dict(por_grupo=list(r.by_group), ponderado=r.loss_pct, punto_central=r.at_centre_pct,
                              punto_inicio=r.by_group[0], ray_tracing=r.ray_tracing_pct,
                              grupos_afectados=r.affected_groups)
               for h, r in study.heights.items()}
    return dict(suma_tabla=study.table_total, heights=heights,
                grupos=[[first, last] for first, last, _ in study.groups],
                validacion=dict(calculado=study.validation_pct, anexo_c=parameters.validation.published_pct))
