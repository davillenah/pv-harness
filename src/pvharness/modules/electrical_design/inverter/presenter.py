"""Spanish texts of the report. Phrases that carry project wording come from the inputs."""
from pathlib import Path

from pvharness.core import language
from pvharness.core.storage import read_json
from pvharness.core.formatting import compact, grouped, join_and, number, table_row
from pvharness.modules.electrical_design.inverter import domain
from pvharness.shared import export_limit, phrases


class Presenter:
    def __init__(self, parameters, context, study):
        self.p, self.context, self.study = parameters, context, study
        self.text = parameters.text
        self.chosen = study.chosen
        self.unit = self.chosen.configuration.inverter

    def _say(self, key, **values):
        return self.text[key].format(**values)

    @staticmethod
    def _relation(key, **values):
        """The load against the inverter power, in words that assume no limitation of the export."""
        words = read_json(Path(__file__).parent / f"words.{language.current()}.json")
        return words[key].format(**values)

    def _boost(self):
        return compact(round((self.p.losses.irradiance_boost - 1) * 100, 1))

    def _protection_rows(self):
        """Table rows of the references the data sheet of the adopted inverter gives; none when it gives none."""
        labels = self._words()["protection_labels"]
        declared = (("anti_islanding", self.unit.anti_islanding), ("dc_rcd", self.unit.dc_rcd_type))
        return "".join("\n" + table_row(labels[key], value) for key, value in declared if value)

    def _table_inverters(self):
        inverters = self.p.inverters
        rows = [table_row(f"**{self.text['inverter_header']}**", *[f"**{i.model}**" for i in inverters]),
                "|---|" + ":---:|" * len(inverters)]
        has_battery = any(i.data.get("battery_inputs", 0) for i in inverters)
        for label, template in self.text["inverter_rows"]:
            if "{battery_" in template and not has_battery:
                continue  # an inverter without a battery input has no battery characteristics to list
            rows.append(table_row(label, *[template.format(protection=i.protection,
                                                           **{k: compact(v) for k, v in i.data.items()})
                                           for i in inverters]))
        return "\n".join(rows)

    def _table_configurations(self):
        head = [h.format(boost=self._boost()) for h in self.text["configuration_headers"]]
        rows = [table_row(*[f"**{h}**" for h in head]), "|" + "|".join([":---:"] * len(head)) + "|"]
        for key, e in self.study.evaluations.items():
            c = e.configuration
            name = self._say("configuration_name", units=c.units, model=c.inverter.model, modules=e.modules)
            rows.append(table_row(
                key, name, number(e.dc_kwp), number(e.ac_kw, 0), number(e.ratio), number(e.dc_max_kw, 0),
                self.text["yes"] if e.within_input_limit else self.text["no"],
                number(e.nominal.clipping_pct, 1) + " %", number(e.boosted.clipping_pct, 1) + " %"))
        return "\n".join(rows)

    def _assessment(self, e):
        c = e.configuration
        values = dict(kwp=number(e.dc_kwp), dc_max=number(e.dc_max_kw, 0), ratio=number(e.ratio),
                      limit=number(self.p.max_dc_ac, 1), removed=e.removed, modules=e.modules,
                      ac=number(e.ac_kw, 0), ac_max=number(c.units * c.inverter.value("pac_max_kw"), 0),
                      clipping=number(e.nominal.clipping_pct, 1))
        if not e.within_input_limit:
            parts = [self._say("exceeds_input", **values)]
        elif e.removed:
            parts = [self._say("removes_modules", **values)]
        else:
            parts = [self._say("uses_all", **values)]
        if e.ratio > self.p.max_dc_ac:
            parts.append(self._say("exceeds_ratio", **values))
        if c.units > 1:
            parts.append(self._say("redundancy", **values))
        return "; ".join(parts)

    def _plan(self):
        return "; ".join(self._say("inverter_plan", index=i + 1, lengths=" + ".join(str(n) for n in lengths))
                         for i, lengths in enumerate(self.study.string_plan))

    def _common(self):
        chosen, unit = self.chosen, self.unit
        units = chosen.configuration.units
        return dict(id=self.study.adopted, units=units, model=unit.model, brand=unit.brand,
                    ac=number(chosen.ac_kw, 0), ac_max=number(units * unit.value("pac_max_kw"), 0),
                    ratio=number(chosen.ratio), modules=chosen.modules, load=number(self.p.load.power_kw, 0),
                    power=number(unit.value("pac_nom_kw"), 0), clipping=number(chosen.nominal.clipping_pct, 1))

    def _specification(self):
        spec, unit, sheet = self.p.specification, self.unit, self.context.datasheet
        per_mppt = unit.value("strings_per_mppt")
        return {
            "SPEC_POWER": self._say("spec_power", **self._common()),
            "SPEC_DC_INPUTS": self._say(
                "spec_dc", vdc=compact(unit.value("vdc_max_v")), low=compact(spec["mppt_range_v"][0]),
                high=compact(spec["mppt_range_v"][1]), mppt=compact(unit.value("mppt_used")),
                strings=compact(per_mppt), current=number(per_mppt * sheet["imp_a"], 0),
                isc=number(per_mppt * sheet["isc_a"], 1)),
            "SPEC_EFFICIENCY": compact(spec["efficiency_min_pct"]),
            "SPEC_EXPORT_RESPONSE": compact(spec["export_response_s"]),
            "SPEC_BATTERY_RANGE": f"{compact(unit.value('battery_min_v'))} a {compact(unit.value('battery_max_v'))}",
        }

    def _limit_sentence(self):
        """The declared export limit, when the project declares one: the surplus is not exported without bound."""
        limit = export_limit.declared_limit_kw(self.context.connection, self.p.grid)
        return "" if limit is None else self._relation("export_limit_declared", limit=compact(limit))

    def _peak_dc_kw(self):
        return domain.peak_condition_dc_kw(self.chosen, self.context.generator)

    def _clipping_comment(self, common):
        """Negligible only when the mean-day clipping is small and the peak does not exceed the AC power."""
        if self._peak_dc_kw() > self.chosen.ac_kw:
            return self._relation("clipping_peak_open", **common)
        small = self.chosen.nominal.clipping_pct < self.text["negligible_clipping_pct"]
        return self._say("clipping_negligible" if small else "clipping_relevant", **common)

    def _peak_condition(self):
        """The design peak (cold cell, peak irradiance) against the AC power and the DC input limit."""
        chosen, context = self.chosen, self.context
        peak = self._peak_dc_kw()
        key = "peak_condition_above" if peak > chosen.ac_kw else "peak_condition_within"
        return self._relation(key, peak=number(peak, 1), ac=number(chosen.ac_kw, 1), dc_max=number(chosen.dc_max_kw, 0),
                              cell=compact(context.cold_cell_c), irradiance=grouped(context.peak_irradiance_w_m2),
                              clipping=number(chosen.nominal.clipping_pct, 1))

    def _table_sensitivity(self):
        """Annual yield and clipping loss of the adopted model at the unit counts that approach each target ratio."""
        words = self._words()
        head = [f"**{h}**" for h in words["sensitivity_headers"]]
        rows = [table_row(*head), "|" + "|".join([":---:"] * len(head)) + "|"]
        for row in self.study.sensitivity:
            e = row.evaluation
            rows.append(table_row(
                ", ".join(number(r, 2) for r in row.targets) or words["sensitivity_none"], str(e.configuration.units),
                number(e.ac_kw, 0), number(e.ratio), words["sensitivity_yes" if e.within_input_limit else "sensitivity_no"],
                grouped(e.nominal.energy_kwh), number(e.nominal.clipping_pct, 1),
                words["sensitivity_adopted"] if row.adopted else words["sensitivity_none"]))
        return "\n".join(rows)

    @staticmethod
    def _words():
        return read_json(Path(__file__).parent / f"words.{language.current()}.json")

    def _comments(self):
        common = self._common()
        covers = self.p.load.power_kw > self.chosen.ac_kw
        cold_ok = self.study.unit_cold_dc_kw <= self.unit.value("pdc_max_kw")
        others = "; ".join(self._say("alternative", id=k, assessment=self._assessment(e))
                           for k, e in self.study.evaluations.items() if k != self.study.adopted)
        return {
            "COLD_RELATION": self.text["below"] if cold_ok else self.text["above"],
            "COLD_COMMENT": self._say("cold_ok" if cold_ok else "cold_exceeded", **common),
            "PEAK_CONDITION": self._peak_condition(),
            "PEAK_COMMENT": self._clipping_comment(common),
            "LOAD_BALANCE": self._say("load_above" if covers else "load_below", **common),
            "LOAD_RELATION": self._relation("export_load_above" if covers else "export_load_below", **common)
                             + self._limit_sentence(),
            "BOOST_CAVEAT": self._relation("boost_caveat") if self._peak_dc_kw() > self.chosen.ac_kw else "",
            "BATTERY_LIMIT": self._say("battery_limited" if covers else "battery_sufficient", **common),
            "ADOPTED_SENTENCE": self._say("adopted", **common),
            "UNITS_SHORT": self._say("unit_short", **common),
            "ADOPTED_INVERTERS": self._say("unit_result", **common),
            "AC_POWER": common["ac"], "AC_POWER_MAX": common["ac_max"],
            "CONCLUSION": self._say("conclusion", alternatives=others, **common),
        }

    def markers(self):
        p, study, chosen, unit = self.p, self.study, self.chosen, self.unit
        sheet, context = self.context.datasheet, self.context
        load_kw = number(p.load.power_kw, 0)
        values = {
            **phrases.by_phases(__file__, context.phases),
            "N": str(context.generator.modules), "MAX_DC_AC": number(p.max_dc_ac, 2), "BOOST_SOURCE": p.losses.irradiance_boost_source,
            "MAX_DC_AC_SOURCE": p.max_dc_ac_source,
            "KWP": number(context.generator.modules * sheet["pmax_w"] / 1000),
            "MODULE_NAME": f"{sheet['brand']} {sheet['model']}", "MODULE_POWER": compact(sheet["pmax_w"]),
            "COUNTRY": p.country, "GRID": p.grid["requirement"], "GRID_SHORT": p.grid["short"],
            "GRID_SPEC": p.grid["specification"], "EXPORT_LIMIT": export_limit.statement(p.grid),
            "LOAD": self._say("load", name=p.load.name, power=load_kw),
            "LOAD_SHORT": self._say("load", name=p.load.short_name, power=load_kw),
            "INVERTER_AVAILABILITY": self.text["availability"], "TABLE_INVERTERS": self._table_inverters(),
            "INVERTER_COMMON": self.text["common_features"],
            "INVERTER_MODELS": join_and(i.model for i in p.inverters),
            "INVERTER_BRANDS": join_and(dict.fromkeys(i.brand for i in p.inverters)),
            "BOOST_PCT": self._boost(), "TILT": compact(context.plane.tilt_deg),
            "AZIMUTH": compact(context.plane.azimuth_deg), "K_DC": number(p.losses.dc_factor, 3),
            "EFFICIENCY": number(unit.value("efficiency_euro_pct"), 0),
            "TABLE_CONFIGURATIONS": self._table_configurations(),
            "TABLE_SENSITIVITY": self._table_sensitivity(),
            "LIST_CONFIGURATIONS": "\n".join(self._say("bullet", id=k, assessment=self._assessment(e))
                                             for k, e in study.evaluations.items()),
            "PLAN": self._plan(), "RATIO": number(chosen.ratio), "IAC_NOM": number(study.iac_nom_a, 1),
            "IAC_MAX": number(study.iac_max_a, 1), "UNIT_PDC_MAX": number(unit.value("pdc_max_kw"), 0),
            "DC_USE_PCT": number(study.unit_dc_use_pct, 0), "COLD_DC": number(study.unit_cold_dc_kw, 1),
            "COLD_CELL": compact(context.cold_cell_c),
            "PEAK_IRRADIANCE": grouped(context.peak_irradiance_w_m2),
            "CLIPPING": number(chosen.nominal.clipping_pct, 1),
            "CLIPPING_BOOST": number(chosen.boosted.clipping_pct, 1),
            "BATTERY_RANGE": f"{compact(unit.value('battery_min_v'))}–{compact(unit.value('battery_max_v'))}",
            "BATTERY_INPUTS": compact(unit.value("battery_inputs")),
            "BATTERY_CURRENTS": f"{compact(unit.value('battery_charge_a'))} + "
                                f"{compact(unit.value('battery_discharge_a'))}",
        }
        values["PROTECTION_ROWS"] = self._protection_rows()
        values.update(self._specification())
        values.update(self._comments())
        return values
