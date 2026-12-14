"""Spanish texts of the report. Phrases that carry project wording come from the inputs."""
from pvharness.core.formatting import compact, grouped, number
from pvharness.modules.energy_yield.production import domain, tables, wording


class Presenter:
    def __init__(self, parameters, context, study):
        self.p, self.context, self.study = parameters, context, study
        self.text = parameters.text

    def _say(self, key, **values):
        return self.text[key].format(**values)

    def _load(self):
        load = self.context.requirements.get("load.profile")
        if load is None:
            return wording.words()["no_load"]["load"]
        return self._say("load", name=load["name"].lower(), power=number(load["power_kw"], 0))

    def _coverage(self):
        demand = self.p.use.demand
        if demand is None or "load.profile" not in self.context.requirements:
            return ""
        efficiency = self.context.requirements["load.profile"].get("efficiency", 1.0)
        found = domain.coverage(demand, efficiency, self.study.energy)
        return self._say("demand", hours=grouped(demand.hours_per_year), low_kw=compact(demand.consumption_low_kw),
                         high_kw=compact(demand.consumption_high_kw), efficiency=compact(round(efficiency * 100, 1)),
                         low=grouped(found.demand_low_kwh), high=grouped(found.demand_high_kwh),
                         low_pct=number(found.low_pct, 0), high_pct=number(found.high_pct, 0)) + "\n\n"

    def _load_comment(self, load, system):
        if load is None:
            return wording.words()["no_load"]["comment"]
        above = load["power_kw"] > system.ac_kw
        return self._coverage() + self._say("load_above" if above else "load_below", load=self._load(),
                                            ac=number(system.ac_kw, 0))

    def _tables(self):
        builder = tables.Tables(self.p, self.context, self.study)
        return {"TABLE_LOSSES": builder.losses(), "TABLE_PR": builder.performance(),
                "TABLE_PRODUCTION": builder.production(), "TABLE_EXCEEDANCE": builder.exceedance(),
                "TABLE_DEGRADATION": builder.degradation(), "TABLE_SENSITIVITY": builder.sensitivity(),
                "TABLE_WINDOWS": builder.windows(), "TABLE_COVERAGE": builder.coverage(),
                "LOAD_BALANCE": builder.load_balance(), "INVERTER_CURVE": self._inverter_curve()}

    def _inverter_curve(self):
        """The part-load efficiency of the inverter, when declared, and the loss it gives (CHG-150)."""
        curve = self.p.inverter_curve
        if curve is None:
            return ""
        said = wording.words()["inverter_curve"]
        points = ", ".join(said["point"].format(load=compact(load), eta=number(eta, 1)) for load, eta in curve.points)
        loss = dict(self.study.fixed_losses)["inverter"]
        return said["text"].format(points=points, source=curve.source, loss=number(loss, 2),
                                   catalogue=number((1 - self.context.system.inverter_efficiency) * 100, 2))

    def _months(self):
        study, names = self.study, self.text["month_names"]
        best, worst = study.best_month, study.worst_month
        return {"BEST_MONTH": names[best], "WORST_MONTH": names[worst],
                "BEST_MONTH_TITLE": names[best].capitalize(), "WORST_MONTH_TITLE": names[worst].capitalize(),
                "BEST_MONTH_KWH": grouped(study.energy_months[best]),
                "WORST_MONTH_KWH": grouped(study.energy_months[worst]),
                "BEST_DAY_KWH": grouped(study.energy_day[best]), "WORST_DAY_KWH": grouped(study.energy_day[worst])}

    def _inputs(self):
        r, system, p = self.context.requirements, self.context.system, self.p
        conditions, sheet = r["design.conditions"], r["pv_module.datasheet"]
        boost = compact(round((r["inverter.clipping"]["boost"] - 1) * 100, 1))
        return {
            "N": str(r["inverter.modules"]), "PMAX": compact(sheet["pmax_w"]), "KWP": number(system.kwp),
            "TILT": number(r["array.tilt"], 0), "AZIMUTH": number(r["array.azimuth"], 0),
            "AC_KW": number(system.ac_kw, 0), "RATIO": number(r["inverter.dc_ac_ratio"]),
            "INVERTERS": self._say("inverters", units=r["inverter.units"],
                                   power=compact(r["inverter.unit"]["pac_nom_kw"])),
            "LOAD": self._load(), "DAY_RISE": number(p.thermal.day_temperature_rise_k, 0),
            "NOCT": number(system.nmot_c, 0), "GAMMA": number(abs(system.g_pmax_pct)),
            "DATABASE": p.irradiance_database, "COLD_CELL": compact(conditions["cold_cell_c"]),
            "PEAK_IRRADIANCE": grouped(conditions["peak_irradiance_w_m2"]), "BOOST_PCT": boost,
            "DEGRADATION_FIRST": compact(p.degradation.first_year_pct),
            "DEGRADATION_ANNUAL": compact(p.degradation.annual_pct), "YEARS": str(p.degradation.years),
            "SIG_IRRADIANCE": number(p.uncertainty_pct["irradiance_pct"], 1),
            "SIG_MODEL": number(p.uncertainty_pct["model_pct"], 1),
            "SIG_LOSSES": number(p.uncertainty_pct["losses_pct"], 1),
            "SIG_YEAR": number(p.uncertainty_pct["variability_pct"], 1),
            "EXCEEDANCE_Z": "; ".join(f"{name}: z = {number(z, 3)}" for name, z in p.exceedance),
        }

    def _boost_comment(self, clipped, system):
        """The annual clipping comes from mean-day profiles: at the peak the AC power may still be the limit."""
        if domain.peak_limited(system):
            return wording.words()["boost_peak_limited"]
        return self._say("boost_clipped" if clipped else "boost_none", clipping=number(system.clipping_boost_pct, 1))

    def _obstacles_declared(self):
        """Names the declared obstacles only when the shading study had some to evaluate."""
        r = self.context.requirements
        declared = r.get("shading.obstacle_basis") != "not-evaluated" and "shading.obstacle_loss" in r
        return wording.words()["obstacles_declared"] if declared else ""

    def _curtailment(self):
        """With and without the export limit; nothing is said when the project declares no limit."""
        found = self.study.curtailment
        if found is None:
            return ""
        key = "curtailment_after_load" if found.after_load else "curtailment"
        return "\n\n" + wording.words()[key].format(
            limit=compact(found.limit_kw), without=grouped(found.without_kwh), with_limit=grouped(found.with_kwh),
            curtailed=grouped(found.curtailed_kwh), pct=number(found.curtailed_pct, 1))

    def _surplus_limit(self):
        """Clause of the surplus text: the export limit and the curtailed share, when the project declares a limit."""
        found = self.study.curtailment
        if found is None:
            return ""
        return wording.words()["surplus_limited"].format(
            limit=compact(found.limit_kw), curtailed=grouped(found.curtailed_kwh), pct=number(found.curtailed_pct, 1))

    def _degradation_note(self):
        """Says what year 1 of the degradation table is: the P50 production with the first-year degradation applied."""
        degradation, study = self.p.degradation, self.study
        applied = domain.first_year_applied_pct(self.p)
        note = wording.words()["degradation_note"].format(
            energy=grouped(study.energy), first=compact(applied),
            annual=compact(degradation.annual_pct), year1=grouped(study.yearly[0]))
        if applied == degradation.first_year_pct:
            return note
        return note + " " + wording.words()["degradation_lid"].format(
            declared=compact(degradation.first_year_pct), lid=compact(self.p.losses.lid_pct), applied=compact(applied))

    def markers(self):
        study, system = self.study, self.context.system
        load = self.context.requirements.get("load.profile")
        clipped = system.clipping_boost_pct >= 0.05
        values = {
            "ANNUAL_PLANE": grouped(study.plane_yearly), "ANNUAL_PLANE_PLAIN": f"{study.plane_yearly:.0f}", "E0": grouped(study.energy), "PR": number(study.pr, 3),
            "YIELD": grouped(study.specific_yield), "P90": grouped(study.exceedance["P90"]),
            "CABLE_LOSS_DC": number(system.dc_loss_pct), "CABLE_LOSS_AC": number(system.ac_loss_pct),
            "SIGMA": number(study.sigma_pct, 1), "PEAK_DC_KW": number(system.peak_dc_kw, 1),
            "EFFECTIVE_KW": number(study.effective_ac_kw, 1),
            "EFFECTIVE_BOOST_KW": number(study.effective_boost_kw, 1),
            "OBSTACLES_DECLARED": self._obstacles_declared(),
            "BOOST_COMMENT": self._boost_comment(clipped, system),
            "ACCUMULATED_KWH": grouped(study.accumulated),
            "AVERAGE_KWH": grouped(study.accumulated / self.p.degradation.years),
            "LAST_YEAR_KWH": grouped(study.yearly[-1]),
            "CAPACITY_FACTOR": number(study.capacity_factor_pct, 1),
            "LOAD_COMMENT": self._load_comment(load, system),
            "CURTAILMENT": self._curtailment(), "SURPLUS_LIMIT": self._surplus_limit(),
            "DEGRADATION_NOTE": self._degradation_note(),
        }
        for part in (self._inputs(), self._months(), self._tables()):
            values.update(part)
        return values
