"""Plugin facade of the storage and autonomy study."""
from dataclasses import asdict, dataclass

from pvharness.contracts.envelope import Output
from pvharness.core.module import Module
from pvharness.modules.energy_storage import domain, parameters
from pvharness.modules.energy_storage.presenter import Presenter


@dataclass(frozen=True)
class Results:
    study: domain.Study
    dc_kwp: float


class EnergyStorageModule(Module):
    def parse(self, raw):
        return parameters.parse(raw)

    def compute(self, p, requirements):
        dc_kwp = requirements["layout.dc_power"]
        return Results(domain.run(p, requirements["system.type"], requirements["solar.monthly"], dc_kwp), dc_kwp)

    def outputs(self, p, results):
        s = results.study
        return [Output("storage.demand", asdict(s.demand), "-"),
                Output("storage.battery", asdict(s.bank), "-"),
                Output("storage.inverter_power", s.inverter_kw, "kW"),
                Output("storage.balance", dict(annual_deficit_kwh=s.annual_deficit_kwh,
                                               annual_surplus_kwh=s.annual_surplus_kwh,
                                               worst_month=s.worst.number, supplied=s.supplied), "-"),
                Output("storage.pv_required_kwp", s.pv_required_kwp, "kWp")]

    def markers(self, p, results):
        return Presenter(p, results.study, results.dc_kwp).markers()

    def serialize(self, p, results):
        return asdict(results.study)

    def blockers(self, p, results):
        s = results.study
        checks = ((s.supplied, "unmet"), (s.bank.discharge_ok, "discharge"))
        # the scope matter never closes until the battery side has an electrical design
        return [p.text["blockers"][key] for passed, key in checks if not passed] + [p.text["blockers"]["scope"]]

    def warnings(self, p, results):
        s = results.study
        found = []
        if not s.supplied:
            found.append("the demand is NOT met in every month: enlarge the array or declare a generator.")
        if not s.bank.discharge_ok:
            found.append("the battery bank cannot deliver the required power.")
        found.append("monthly average balance: runs of cloudy days are only covered by the adopted autonomy.")
        return found
