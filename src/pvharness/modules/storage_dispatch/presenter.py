"""Presenter: battery dispatch -> text of every template marker."""
from pvharness.core.formatting import grouped, number


class Presenter:
    def __init__(self, results):
        self.p, self.s = results.parameters, results.study

    def markers(self):
        p, s = self.p, self.s
        a, b = s.without, s.with_battery
        return {
            "USABLE": number(p.usable_kwh, 1), "POWER": number(p.power_kw, 1), "ETA_RT": number(p.round_trip_pct, 1),
            "SOURCE": p.source, "PV": grouped(a.pv_kwh), "LOAD": grouped(a.load_kwh), "DIRECT": grouped(a.direct_kwh),
            "CHARGED": grouped(b.charged_kwh), "DISCHARGED": grouped(b.discharged_kwh),
            "LOSS": grouped(b.charged_kwh - b.discharged_kwh),
            "EXPORT_0": grouped(a.export_kwh), "EXPORT_1": grouped(b.export_kwh),
            "IMPORT_0": grouped(a.import_kwh), "IMPORT_1": grouped(b.import_kwh),
            "SC_0": number(s.self_consumption_without * 100, 1), "SC_1": number(s.self_consumption_with * 100, 1),
            "AU_0": number(s.autarky_without * 100, 1), "AU_1": number(s.autarky_with * 100, 1),
            "CYCLES": number(s.cycles, 0),
        }
