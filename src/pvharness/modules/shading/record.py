"""Adapter: study -> calculation record with the keys of the legacy memo."""
from pvharness.core.formatting import compact


def build(study):
    data = {compact(h).replace(",", "."): dict(por_grupo=list(r.by_group), perd_pct=r.loss_pct,
                                               n_afect=r.affected, max_mod=r.last_module)
            for h, r in study.heights.items()}
    data.update(iam_pct=study.incidence_pct, elmin=study.winter_elevation,
                tabla=[list(row) for row in study.distances])
    return data
