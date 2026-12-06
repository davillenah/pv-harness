"""Adapter: study -> calculation record."""
from dataclasses import asdict

from pvharness.modules.module_fit import domain


def build(results):
    g = results.geometry
    candidates, combinations, admissible = domain.totals(results.fits)
    return {
        "geometry": dict(length_m=float(g.length_m), width_m=float(g.width_m), gap_m=float(g.gap_m),
                         tilt_deg=results.tilt_deg, max_overhang_m=float(g.max_overhang_m), max_rows=g.max_rows,
                         modules_removed=g.modules_removed, structure_allowance=asdict(g.allowance)),
        "fit": domain.to_data(results.fits),
        "totals": dict(candidates=candidates, combinations=combinations, admissible=admissible),
    }
