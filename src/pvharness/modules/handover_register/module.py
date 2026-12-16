"""Plugin facade of the equipment, certificate and warranty register."""
from dataclasses import asdict

from pvharness.contracts.envelope import Output
from pvharness.core.module import Module
from pvharness.modules.handover_register import domain, parameters
from pvharness.modules.handover_register.presenter import Presenter, words


class HandoverRegisterModule(Module):
    def parse(self, raw):
        return parameters.parse(raw)

    def compute(self, p, r):
        return domain.run(p, r["pv_module.datasheet"], r["inverter.unit"], r["inverter.units"], r["dc.strings"])

    def outputs(self, p, results):
        return [Output("equipment_register.entries", [asdict(e) for e in results.equipment], "-")]

    def markers(self, p, results):
        return Presenter(p, results).markers()

    def serialize(self, p, results):
        return dict(equipment=[asdict(e) for e in results.equipment], modules=len(results.modules),
                    inverters=len(results.inverters))

    def warnings(self, p, results):
        return [words()["open_warranty"].format(kind=words()["kinds"][k]) for k in results.open_warranties]
