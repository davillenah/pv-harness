"""Plugin facade of the wind study of a ground mounted fixed tilt array."""
from dataclasses import dataclass, replace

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
    profile: object = None  # domain.ProfileCheck when the profile is declared
    clamp_kn: object = None  # tension of one clamp when the clamps are declared
    support: object = None  # domain.SupportActions
    foundation: object = None  # domain.FoundationActions when the foundations are declared
    zones: tuple = ()  # domain.zone_checks against the foundation tests that the site loads study publishes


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
        support = study.elements[1]
        profile = None
        if p.profile is not None:
            design_kpa = max(abs(v) for pair in support.combinations_kpa.values() for v in pair)
            wind_kpa = study.qh_pa * sum(support.gcn[2]) / 1000
            service = domain.service_pressure(dead, study.snow_kpa, wind_kpa, geometry.tilt_deg)
            profile = domain.profile_check(p.profile, p.structure.support_spacing_m, geometry.chord_m, design_kpa, service)
        actions = domain.support_actions(support, geometry.tilt_deg)
        foundation, zones = None, ()
        if p.foundations is not None:
            foundation = domain.foundation_actions(actions, p.foundations.per_support, p.foundations.post_spacing_m)
            tests = _value(r.get("foundation.checks"), "zones") or ()
            zones = tuple(domain.zone_checks(foundation, tests))
        results = Results(study, geometry, frequency is not None, snow is not None, module_kpa,
                          design("front_test_load_pa"), design("rear_test_load_pa"), factor, profile,
                          support=actions, foundation=foundation, zones=zones)
        if p.clamps is not None:
            suction = presenter.module_check(results)["up_kpa"]
            results = replace(results, clamp_kn=domain.clamp_tension(area, suction, p.clamps.per_module))
        return results

    def outputs(self, p, results):
        s = results.study
        support, a, f = s.elements[1], results.support, results.foundation
        forces = dict(normal_kn=support.fn_kn[2], moment_knm=support.mc_knm[2], uplift_kn=max(0.0, a.uplift_kn),
                      horizontal_kn=a.horizontal_kn,
                      foundation_tension_kn=None if f is None else f.tension_kn,
                      foundation_lateral_kn=None if f is None else f.lateral_kn)
        return [Output("ground_wind.velocity_pressure", s.qh_pa, "N/m2"),
                Output("ground_wind.support_forces", forces, "-"),
                Output("ground_wind.module_check", presenter.module_check(results), "-")]

    def markers(self, p, results):
        return presenter.markers(p, results)

    def serialize(self, p, results):
        return presenter.record(results)

    def blockers(self, p, results):
        return presenter.open_matters(results, p)
