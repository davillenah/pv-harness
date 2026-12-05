"""Study -> text of every template marker."""
from pvharness.core.formatting import bold, compact, grouped, number, table_row


class Presenter:
    def __init__(self, parameters, study, dc_kwp):
        self.p, self.study, self.dc_kwp = parameters, study, dc_kwp
        self.text = parameters.text

    def _table(self, key, rows):
        headers = self.text["headers"][key]
        return "\n".join([table_row(*[bold(h) for h in headers]), "|" + "---|" * len(headers),
                          *[table_row(*row) for row in rows]])

    def _loads(self):
        return self._table("loads", [
            [i.name, i.quantity, compact(i.power_w), compact(i.hours_per_day), number(i.simultaneity),
             number(i.quantity * i.power_w * i.hours_per_day / 1000),
             self.text["yes" if i.essential else "no"]] for i in self.p.loads])

    def _months(self):
        return self._table("months", [
            [self.text["months"][m.number - 1], number(m.pv_kwh_day, 1), number(m.needed_kwh_day, 1),
             grouped(m.surplus_kwh), grouped(m.deficit_kwh)] for m in self.study.months])

    def _verdict(self):
        s = self.study
        key = "grid" if s.system == "hybrid" else "autonomous" if s.annual_deficit_kwh <= 1e-9 else \
            "generator" if s.generator_covers_demand else "unmet"
        return self.text["verdict"][key].format(deficit=grouped(s.annual_deficit_kwh),
                                                hours=grouped(s.generator_hours or 0))

    def markers(self):
        s, b = self.study, self.p.battery
        return {
            "SYSTEM": self.text["systems"][s.system], "KWP": number(self.dc_kwp),
            "DAILY_KWH": number(s.demand.daily_kwh), "ESSENTIAL_KWH": number(s.demand.essential_daily_kwh),
            "CONTINUOUS_KW": number(s.demand.continuous_kw), "ESSENTIAL_KW": number(s.demand.essential_kw),
            "SURGE_KW": number(s.demand.surge_kw), "INVERTER_KW": number(s.inverter_kw),
            "AUTONOMY_DAYS": compact(b.autonomy_days), "BACKUP_HOURS": compact(b.backup_hours),
            "DOD_PCT": number(b.depth_of_discharge * 100, 0), "CHARGE_PCT": number(b.charge_efficiency * 100, 0),
            "DISCHARGE_PCT": number(b.discharge_efficiency * 100, 0),
            "INVERTER_PCT": number(self.p.inverter_efficiency * 100, 0),
            "MARGIN": number(self.p.inverter_margin), "PR": number(self.p.performance_ratio),
            "UNIT_KWH": number(b.unit_capacity_kwh), "REQUIRED_KWH": number(s.bank.required_kwh, 1),
            "UNITS": str(s.bank.units), "INSTALLED_KWH": number(s.bank.installed_kwh, 1),
            "DISCHARGE_C": number(s.bank.discharge_c), "MAX_C": number(b.max_discharge_c),
            "GENERATOR": self.text["undefined"] if self.p.generator_kw is None else
            f"{compact(self.p.generator_kw)} kW",
            "WORST_MONTH": self.text["months"][s.worst.number - 1],
            "PV_REQUIRED": number(s.pv_required_kwp), "SURPLUS": grouped(s.annual_surplus_kwh),
            "DEFICIT": grouped(s.annual_deficit_kwh), "VERDICT": self._verdict(),
            "TABLE_LOADS": self._loads(), "TABLE_MONTHS": self._months()}
