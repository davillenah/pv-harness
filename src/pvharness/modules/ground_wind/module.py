"""Plugin facade of the wind study of a ground mounted fixed tilt array."""
from dataclasses import dataclass

from pvharness.contracts.envelope import Output
from pvharness.core.module import Module
from pvharness.modules.ground_wind import domain, parameters, presenter


@dataclass(frozen=True)
class Dynamics:
    frequency_hz: float
    damping: float


@dataclass(frozen=True)
class Loads:
    dead_kpa: float
    snow_kpa: float


@dataclass(frozen=True)
class Results:
    study: domain.Study
    geometry: domain.Geometry
    frequency_known: bool
    snow_known: bool
    module_kpa: float  # weight of the module per unit of its area
    front_design_kpa: object  # module test loads divided by the safety factor of the design basis
    rear_design_kpa: object
    safety_factor: float


def _value(check, key):
    return (check or {}).get("values", {}).get(key)


def gather(p, r):
    length, width = r["pv_module.length"], r["pv_module.width"]
    chord = length if r["layout.configuration"] == "Portrait" else width
    tilt = r["array.tilt"]
    rise = chord * domain.math.sin(domain.math.radians(tilt))
    s = p.structure
    return domain.Geometry(tilt, chord, s.lower_edge_m + rise / 2, r["layout.row_pitch"], r["layout.occupied_length"],
                           r["layout.rows"], s.gap_m, s.opening_m, s.blockage_pct)


class GroundWindModule(Module):
    def parse(self, raw):
        return parameters.parse(raw)

    def compute(self, p, r):
        geometry = gather(p, r)
        frequency, snow = _value(r.get("dynamic.check"), "frequency_hz"), _value(r.get("snow.check"), "load_pa")
        area = r["pv_module.length"] * r["pv_module.width"]
        module_kpa = r["pv_module.weight"] * domain.GRAVITY / area / 1000
        dead = module_kpa + p.structure.dead_load_kpa
        # without the natural frequency Ns = 0 gives the largest dynamic coefficients of figure 4.5-11
        dynamics = Dynamics(frequency or 0.0, p.structure.damping)
        elements = ((presenter.ELEMENTS[0], area), (presenter.ELEMENTS[1], p.structure.support_spacing_m * geometry.chord_m),
                    (presenter.ELEMENTS[2], geometry.row_length_m * geometry.chord_m))
        study = domain.run(p.climate, geometry, dynamics, Loads(dead, (snow or 0.0) / 1000), elements)
        factor = r["design.conditions"]["load_safety_factor"]
        mechanical = r["pv_module.mechanical"]
        design = lambda key: None if mechanical.get(key) is None else mechanical[key] / factor / 1000
        return Results(study, geometry, frequency is not None, snow is not None, module_kpa,
                       design("front_test_load_pa"), design("rear_test_load_pa"), factor)

    def outputs(self, p, results):
        s = results.study
        support = s.elements[1]
        return [Output("ground_wind.velocity_pressure", s.qh_pa, "N/m2"),
                Output("ground_wind.support_forces", dict(normal_kn=support.fn_kn[2], moment_knm=support.mc_knm[2],
                                                          uplift_kn=-min(0.0, support.combinations_kpa["3"][1]) * support.area_m2),
                       "-"),
                Output("ground_wind.module_check", presenter.module_check(results), "-")]

    def markers(self, p, results):
        return presenter.markers(p, results)

    def serialize(self, p, results):
        return presenter.record(results)

    def blockers(self, p, results):
        return presenter.open_matters(results)
