"""Adapter: study -> calculation record."""
from pvharness.core.formatting import compact


def build(study):
    data = {compact(h).replace(",", "."): dict(by_group=list(r.by_group), loss_pct=r.loss_pct,
                                               affected=r.affected, last_module=r.last_module)
            for h, r in study.heights.items()}
    data.update(incidence_pct=study.incidence_pct, winter_elevation_deg=study.winter_elevation,
                table=[list(row) for row in study.distances])
    return data
