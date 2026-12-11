"""Markdown tables of the production report."""
from pvharness.core.formatting import bold, compact, grouped, number, table_row
from pvharness.modules.energy_yield.production import domain, wording


def table(headers, rows, alignment=None):
    marks = alignment or [":---:"] * len(headers)
    return "\n".join([table_row(*headers), "|" + "|".join(marks) + "|"] + [table_row(*row) for row in rows])


class Tables:
    def __init__(self, parameters, context, study):
        self.p, self.context, self.study = parameters, context, study
        self.text = parameters.text

    def _headers(self, key, **values):
        return [bold(h.format(**values)) for h in self.text[key]]

    def losses(self):
        labels, said = self.text["loss_labels"], wording.words()["cascade"]
        steps = domain.cascade(self.context.system, self.study)
        decimals = {"thermal": 1, "clipping": 1}
        rows = [[said["reference"], "–", grouped(steps[0][2])]]
        rows += [[labels[key], number(value, decimals.get(key, 2)), grouped(energy)] for key, value, energy in steps[1:]]
        headers = self._headers("loss_headers") + [bold(said["energy"])]
        return table(headers, rows, [":---", ":---:", ":---:"])

    def performance(self):
        headers = [bold(self.text["month"])] + [bold(m) for m in self.text["months"]]
        rows = [[bold(self.text["thermal_row"])] + [number(v * 100, 1) for v in self.study.thermal],
                [bold(self.text["pr_row"])] + [number(v, 3) for v in self.study.pr_months]]
        return table(headers, rows, [":---"] + [":---:"] * 12)

    def production(self):
        study, months = self.study, self.context.system.months
        headers = [bold(self.text["month"])] + [bold(m) for m in self.text["months"] + [self.text["year"]]]
        values = [
            [number(m["HT"]) for m in months] + [number(self.context.system.poa_daily)],
            [number(v, 3) for v in study.pr_months] + [number(study.pr_before_clipping, 3)],
            [grouped(v) for v in study.energy_months] + [grouped(study.energy)],
            [grouped(v) for v in study.energy_day] + [grouped(study.energy / 365)]]
        rows = [[bold(label)] + cells for label, cells in zip(self.text["production_rows"], values)]
        return table(headers, rows, [":---"] + [":---:"] * 13)

    def exceedance(self):
        kwp = self.context.system.kwp
        return table(self._headers("exceedance_headers"),
                     [[name, grouped(v), grouped(v / kwp)] for name, v in self.study.exceedance.items()])

    def degradation(self):
        study = self.study
        rows = [[year, grouped(study.yearly[year - 1]),
                 number((1 - study.yearly[year - 1] / study.energy) * 100, 1) + " %"]
                for year in self.p.degradation.report_years]
        return table(self._headers("degradation_headers"), rows)

    def sensitivity(self):
        study, system = self.study, self.context.system
        base = study.pr_before_clipping
        rows = []
        for offset in self.p.use.pr_offsets:
            pr = base + offset
            energy = system.kwp * system.poa_daily * 365 * pr * (1 - system.clipping_pct / 100)
            rows.append([number(pr, 3) + (self.text["calculated"] if offset == 0 else ""), grouped(energy),
                         number(offset / base * 100, 1) + " %"])
        return table(self._headers("sensitivity_headers"), rows)

    def _no_load(self):
        return wording.words()["no_load"]["table"]

    def windows(self):
        if "load.profile" not in self.context.requirements:
            return self._no_load()
        total = self.study.energy
        rows = [[self.text["window"].format(hours=compact(w)) if w < 24 else self.text["all_day"],
                 number(share * 100, 0), grouped(share * total), grouped((1 - share) * total)]
                for w, share in self.study.self_use.items()]
        return table(self._headers("window_headers"), rows)

    def load_balance(self):
        """Monthly coverage of the declared demand and hourly balance of the declared load profile, when given."""
        use, said, parts = self.p.use, wording.words()["balance"], []
        if use.monthly_demand_kwh:
            rows = [[name, grouped(d), grouped(e), number(min(1, e / d) * 100, 0) + " %" if d else "–"]
                    for name, d, e in zip(self.text["month_names"], use.monthly_demand_kwh, self.study.energy_months)]
            total_d, total_e = sum(use.monthly_demand_kwh), self.study.energy
            covered = sum(min(d, e) for d, e in zip(use.monthly_demand_kwh, self.study.energy_months))
            rows.append([bold(c) for c in (said["year"], grouped(total_d), grouped(total_e),
                                           number(covered / total_d * 100, 0) + " %" if total_d else "–")])
            parts += [said["monthly"].format(source=use.demand_source), table([bold(h) for h in said["monthly_headers"]], rows,
                                                                              [":---", ":---:", ":---:", ":---:"])]
        if use.daily_profile_kw:
            pv, used, surplus, grid = domain.load_balance(self.context.system, self.study, use.daily_profile_kw)
            rows = [[f"{h:02d}–{h + 1:02d}", number(load, 1), number(p, 1), number(min(load, p), 1)]
                    for h, (load, p) in enumerate(zip(use.daily_profile_kw, pv))]
            days = sum(m["days"] for m in self.context.system.months)
            totals = said["profile_total"].format(daily=grouped(sum(use.daily_profile_kw)),
                                                  yearly=grouped(sum(use.daily_profile_kw) * days))
            if use.monthly_demand_kwh:
                totals += " " + said["profile_against_monthly"].format(monthly=grouped(sum(use.monthly_demand_kwh)))
            parts += [said["hourly"].format(source=use.demand_source, used=grouped(used), surplus=grouped(surplus),
                                            grid=grouped(grid), share=number(100 * used / self.study.energy, 0))
                      + " " + totals,
                      table([bold(h) for h in said["hourly_headers"]], rows)]
        return "\n\n".join(parts)

    def coverage(self):
        if "load.profile" not in self.context.requirements:
            return self._no_load()
        study = self.study
        power = self.context.requirements["load.profile"]["power_kw"]
        daily, worst = study.energy / 365, study.energy_day[study.worst_month]
        rows = []
        for hours in self.p.use.usage_hours:
            demand = power * hours
            rows.append([self.text["usage"].format(hours=compact(hours), power=compact(power)), grouped(demand),
                         number(min(1, daily / demand) * 100, 0) + " %",
                         number(min(1, worst / demand) * 100, 0) + " %"])
        return table(self._headers("coverage_headers", month=self.text["month_names"][study.worst_month]), rows)
