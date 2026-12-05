"""Adapter: selection -> calculation record.

The keys "puntajes", "total" and "calculos" are the interface of the legacy memos FV-MC-06, 07 and 12.
"""
from dataclasses import asdict

from pvharness.modules.module_selection.domain import weighted_scores


def _evaluation(item):
    return dict(layouts={name: asdict(layout) for name, layout in item.layouts.items()},
                best=item.best, kwp=item.kwp, eligible=item.eligible)


def build(parameters, tilt_deg, selection):
    g = parameters.geometry
    evaluations = selection.evaluations
    return {
        "puntajes": parameters.score_matrix["scores"],
        "total": weighted_scores(parameters.score_matrix),
        "calculos": {k: asdict(v.electrical) for k, v in evaluations.items() if v.electrical},
        "geometry": dict(length_m=float(g.length_m), width_m=float(g.width_m), gap_m=float(g.gap_m),
                         tilt_deg=tilt_deg, max_overhang_m=float(g.max_overhang_m), max_rows=g.max_rows,
                         modules_removed=g.modules_removed, structure_allowance=asdict(g.allowance)),
        "evaluation": {k: _evaluation(v) for k, v in evaluations.items()},
        "ranking": list(selection.ranking),
        "selected": selection.selected,
    }
