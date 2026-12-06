"""Plugin facade of the wind study."""
from dataclasses import dataclass, replace

from pvharness.contracts.envelope import Output
from pvharness.core.formatting import number
from pvharness.core.module import Module
from pvharness.modules.wind_action import domain, figures, parameters, record, tilt_policy
from pvharness.modules.wind_action.presenter import Presenter


@dataclass(frozen=True)
class Inputs:
    array: domain.Array
    azimuth: float
    configuration: str
    model: str
    length_m: float
    width_m: float
    overhang_m: float
    optimum_tilt: float


@dataclass(frozen=True)
class Results:
    inputs: Inputs
    study: domain.Study
    placed: object = None  # the parameters with the safety factor of the design basis


def gather(r):
    """Translate published values into the vocabulary of this study."""
    length, width = r["pv_module.length"], r["pv_module.width"]
    chord = length if r["layout.configuration"] == "Portrait" else width
    mechanical = r["pv_module.mechanical"]
    array = domain.Array(r["array.tilt"], r["layout.module_count"], r["layout.module_area"], chord,
                         r["layout.projected_width"], r["layout.pitch"], length * width, r["pv_module.weight"],
                         mechanical.get("rear_test_load_pa"), mechanical.get("front_test_load_pa"))
    geometry = r["structure.geometry"]
    return Inputs(array, r["array.azimuth"], r["layout.configuration"], r["pv_module.model"], geometry["length_m"],
                  geometry["width_m"], r["layout.overhang_per_side"], r["solar.optimum_tilt"])


class WindActionModule(Module):
    def parse(self, raw):
        return parameters.parse(raw)

    def compute(self, p, requirements):
        inputs = gather(requirements)
        factor = requirements["design.conditions"]["load_safety_factor"]
        placed = replace(p, fixing=replace(p.fixing, safety_factor=factor))
        return Results(inputs, domain.run(placed, inputs.array, inputs.length_m), placed)

    def outputs(self, p, results):
        s = results.study
        edge = s.capacity.suction_by_zone[domain.EDGE]
        return [Output("wind.velocity_pressure", s.qh_n_m2, "N/m2"),
                Output("wind.global_uplift", s.uplift_kn, "kN"),
                Output("wind.global_downforce", s.downforce_kn, "kN"),
                Output("wind.horizontal_force", s.horizontal_kn, "kN"),
                Output("wind.local_suction_max", edge, "kPa"),
                Output("wind.local_pressure_max", s.capacity.down_max_kpa, "kPa"),
                Output("wind.module_capacity_ok", s.capacity.all_ok, "-"),
                Output("wind.required_rear_test_load", edge * results.placed.fixing.safety_factor, "kPa"),
                Output("wind.design_basis", dict(speed_m_s=p.climate.speed_m_s, exposure=p.exposure.adopted,
                                                 gust=p.climate.gust, height_m=p.structure_height_m,
                                                 risk_category=p.climate.risk_category,
                                                 service_divisor=p.climate.service_divisor), "-", "input"),
                Output("wind.fastener_suction_max", s.capacity.suction_by_zone[domain.FASTENER], "kPa"),
                Output("wind.zones", {k: dict(suction_kpa=-z.envelope_kpa, pressure_kpa=z.down_kpa)
                                      for k, z in s.zones.items()}, "kPa"),
                Output("wind.module_rating", dict(rear_design_kpa=s.capacity.rear_kpa), "kPa", "declared"),
                Output("wind.self_weight", s.dead_load_kn, "kN")]

    def markers(self, p, results):
        admissible = tilt_policy.admissible_tilts(results.placed, results.inputs.array, results.study.qh_n_m2)
        return Presenter(results.placed, results.inputs, results.study, admissible).markers()

    def serialize(self, p, results):
        return record.build(results.placed, results.inputs.array, results.study)

    def figures(self, p, results, directory):
        return figures.draw(results.placed, results.inputs, results.study, directory)

    def blockers(self, p, results):
        v = results.study.validity
        if v.inside or v.accepted:
            return []
        return [p.text["range"]["blocker"].format(ratio=number(v.height_ratio))]

    def proposals(self, p, results):
        return tilt_policy.proposals(results.placed, results.inputs.array, results.study.qh_n_m2, results.inputs.optimum_tilt)

    def warnings(self, p, results):
        notes = []
        if not results.study.capacity.all_ok:
            notes.append("module wind capacity is NOT satisfied or unknown; certified clamping or another module.")
        if not results.study.validity.inside:
            notes.append("the geometry is outside the height ratio range of the free roof figures.")
        if p.max_structure_uplift_kn is None:
            notes.append("uplift admitted by the existing structure is unknown; tilt is not changed automatically.")
        return notes
