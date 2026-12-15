"""Plugin facade of the structural data sheet."""
from dataclasses import asdict

from pvharness.contracts.envelope import Output
from pvharness.core.module import Module
from pvharness.modules.structural_handover import domain, parameters
from pvharness.modules.structural_handover.presenter import Presenter


def generator(r):
    sheet, unit = r["pv_module.datasheet"], r.get("inverter.unit") or {}
    return domain.Generator(
        r["layout.module_count"], sheet["brand"], sheet["model"], sheet["pmax_w"], sheet["technology"],
        sheet["length_m"], sheet["width_m"], sheet["thickness_m"], sheet["weight_kg"], float(r["array.tilt"]),
        float(r["array.azimuth"]), str(r.get("layout.configuration") or "portrait").lower() != "landscape",
        r.get("layout.rows"), r.get("layout.pitch"), r.get("layout.occupied_length"), r.get("inverter.units"),
        " ".join(x for x in (unit.get("brand"), unit.get("model")) if x) or None, unit.get("weight_kg"))


class StructuralHandoverModule(Module):
    def parse(self, raw):
        return parameters.parse(raw)

    def compute(self, p, requirements):
        return domain.run(generator(requirements))

    def outputs(self, p, results):
        return [Output("handover.structural", dict(modules_kg=results.total_weight_kg,
                                                  inverters_kg=results.inverter_total_kg,
                                                  rise_m=results.rise_m, projection_m=results.projection_m,
                                                  test_load_front_pa=p.test_load_front_pa,
                                                  test_load_rear_pa=p.test_load_rear_pa), "-")]

    def markers(self, p, results):
        return Presenter(p, results).markers()

    def serialize(self, p, results):
        return dict(generator=asdict(results.generator), total_weight_kg=results.total_weight_kg,
                    slope_m=results.slope_m, rise_m=results.rise_m, projection_m=results.projection_m,
                    inverter_total_kg=results.inverter_total_kg)

    def warnings(self, p, results):
        return [] if p.questions else ["The structural data sheet lists no open question for the structural engineer."]
