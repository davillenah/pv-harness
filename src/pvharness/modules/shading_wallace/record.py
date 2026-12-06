"""Adapter: study -> calculation record."""


def build(parameters, study):
    heights = {f"{h:g}": dict(by_group=list(r.by_group), weighted_pct=r.loss_pct, centre_point_pct=r.at_centre_pct,
                              start_point_pct=r.by_group[0], ray_tracing=r.ray_tracing_pct,
                              affected_groups=r.affected_groups)
               for h, r in study.heights.items()}
    return dict(table_total=study.table_total, heights=heights,
                groups=[[first, last] for first, last, _ in study.groups],
                validation=dict(calculated_pct=study.validation_pct, published_annex_c_pct=parameters.validation.published_pct))
