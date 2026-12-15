"""Spanish texts of the report. Phrases that carry project wording come from the inputs."""
from pathlib import Path

from pvharness.core import language
from pvharness.core.formatting import compact, latex, grouped, number, table_row
from pvharness.core.storage import read_json
from pvharness.modules.electrical_design.dc import domain
from pvharness.shared import strings as plans


class Presenter:
    def __init__(self, parameters, context, study):
        self.p, self.context, self.study = parameters, context, study
        self.text = parameters.text
        self.module, self.inverter = context.site.module, context.site.inverter
        plan = study.plan or context.site.string_plan
        found = plans.distinct_lengths(plan)
        self.lengths = f" {self.text['and_word']} ".join(str(n) for n in found)
        self.longest, self.shortest = found[0], found[-1]
        self.plan = "; ".join(self._say("inverter_plan", index=i + 1, lengths=" + ".join(str(n) for n in group))
                              for i, group in enumerate(plan))

    def _word(self, key):
        """The project wording, or the module's own when the project predates the key."""
        if key in self.text:
            return self.text[key]
        return read_json(Path(__file__).parent / f"words.{language.current()}.json")[key]

    def _say(self, key, **values):
        return self._word(key).format(**values)

    def _ampacity_sentence(self):
        """The ampacity of the adopted section: from the stored table, or the declared pair of the inputs."""
        study, cable = self.study, self.p.cable
        values = dict(under=compact(cable.ambient_under_modules_c), factor=number(study.ampacity_factor),
                      iz=number(study.ampacity_a, 1), relation=self.text["greater" if study.ampacity_ok else "lower"],
                      isc=number(study.design_current_a))
        sun = self._sun_note()
        if cable.ampacity_30c_a is not None:
            return sun + self._say("ampacity", minimum=compact(cable.minimum_section_mm2),
                             ampacity=number(cable.ampacity_30c_a, 0), source=cable.ampacity_source, **values)
        which = self._word("adopted_smallest" if study.per_string else "adopted_single")
        return sun + self._say("ampacity_derived", section=compact(study.sections[0]), which=which, base=number(study.ampacity_base_a, 0),
                         method=self._word(f"installation_{cable.installation}"), temp=compact(cable.conductor_temperature_c),
                         **values)

    def _sun_note(self):
        """The cable runs in direct sunlight: the factor is stated before the ampacity sentence, which includes it."""
        if not self.p.cable.sun_exposed:
            return ""
        said = read_json(Path(__file__).parent / f"words.{language.current()}.json")["sun_factor"]
        return " " + said.format(factor=number(self.p.cable.sun_factor))

    def _table(self, headers, rows):
        return "\n".join([table_row(*[f"**{h}**" for h in headers]),
                          "|" + "|".join([":---:"] * len(headers)) + "|"] + [table_row(*row) for row in rows])

    def _sections(self):
        return domain.joined(self.study.sections, self.text["and_word"])

    def _string_rows(self):
        study = self.study
        rows = [[s.id, f"{s.inverter} / {s.mppt}", f"{s.first}–{s.last}", s.modules, grouped(s.voc_cold_v),
                 grouped(s.vmp_hot_v), grouped(s.vmp_cold_v), number(s.kwp), number(s.length_m, 0),
                 number(s.drops[s.section_mm2])] for s in study.strings]
        if not study.per_string:
            return [h.format(section=compact(study.section_mm2)) for h in self.text["string_headers"]], rows
        rows = [row[:-1] + [f"{compact(s.section_mm2)} mm²", row[-1]] for row, s in zip(rows, study.strings)]
        return self._word("string_headers_per_string"), rows

    def _tables(self):
        study = self.study
        limit = number(self.p.cable.max_drop_pct, 1)
        strings = self._table(*self._string_rows())
        sections = self._table(
            [h.format(limit=limit) for h in self.text["section_headers"]],
            [[f"{compact(s)} mm²", number(v), self.text["yes"] if v <= self.p.cable.max_drop_pct
              else self.text["no"]] for s, v in study.worst_drop.items()])
        mppt = self._table(self.text["mppt_headers"], [
            [c.inverter, c.mppt, c.modules, number(c.kwp), number(c.imp_a), number(c.isc_a),
             number(self.inverter.mppt_current_a, 0), number(self.inverter.mppt_isc_a, 0)] for c in study.channels])
        return {"TABLE_STRINGS": strings, "TABLE_SECTIONS": sections, "TABLE_MPPT": mppt}

    def _placement(self):
        ranges, strings = [], self.study.strings
        for index in sorted({s.inverter for s in strings}):
            own = [s for s in strings if s.inverter == index]
            ranges.append(self._say("placement_range", index=index, first=own[0].first, last=own[-1].last))
        place = self._say("placement", location=self.p.position.description, x=number(self.study.inverter_x_m, 0))
        joined = "; ".join(ranges)
        return {"INVERTER_PLACEMENT": f"{place} {joined[0].upper()}{joined[1:]}."}

    def _comments(self):
        study, module, inverter, cable = self.study, self.module, self.inverter, self.p.cable
        per_mppt = inverter.strings_per_mppt
        units = len(self.context.site.string_plan)
        use = self.longest * module.voc_cold_v / inverter.vdc_max_v * 100
        section = self._sections()
        drop = number(study.drop_max_pct)
        free = inverter.mppt_count - max(c.mppt for c in study.channels)
        mppt = self._say("mppt_ok" if study.currents_ok else "mppt_fail", count=per_mppt,
                         imp=number(per_mppt * module.imp_a), isc=number(per_mppt * module.isc_a))
        ampacity = self._ampacity_sentence()
        sized = self._say("section_ok" if study.drop_ok else "section_fail", section=section,
                          limit=number(cable.max_drop_pct, 1), drop=drop)
        if study.per_string:
            said = [self._say("section_count", count=sum(s.section_mm2 == x for s in study.strings), section=compact(x))
                    for x in study.sections]
            counts = f"{', '.join(said[:-1])} {self.text['and_word']} {said[-1]}"
            sized = self._say("section_per_string", limit=number(cable.max_drop_pct, 1), counts=counts, drop=drop)
        fuse = dict(count=per_mppt, reverse=number(study.reverse_current_a), fuse=number(module.series_fuse_a, 0))
        passed = study.voltages_ok and study.currents_ok
        return {
            "PARALLEL_SENTENCE": self._say("parallel", count=per_mppt),
            "WINDOW_COMMENT": self._say("window_ok" if study.voltages_ok else "window_fail", lengths=self.lengths,
                                        vdc=grouped(inverter.vdc_max_v)),
            "STRING_CHECK": self._say(
                "string_check", nmax=self.longest, nmin=self.shortest, voc=grouped(self.longest * module.voc_cold_v),
                vdc=grouped(inverter.vdc_max_v), vmp_cold=grouped(self.longest * module.vmp_cold_v),
                mppt_high=grouped(inverter.mppt_max_v), vmp_hot=grouped(self.shortest * module.vmp_hot_v),
                vfull=grouped(inverter.vfull_min_v)),
            "MPPT_COMMENT": mppt + (self._say("mppt_free", free=free) if free else ""),
            "SECTION_COMMENT": sized + ampacity + self.text["drop_note"],
            "FUSE_CRITERION": self._say("fuse_needed" if study.fuses_needed else "fuse_not_needed", **fuse),
            "FUSE_RESULT": self.text["fuse_result_yes" if study.fuses_needed else "fuse_result_no"],
            "CONCLUSION": self._say(
                "conclusion", modules=self.context.module_count, strings=len(study.strings), lengths=self.lengths,
                units=units, location=self.p.position.description,
                limits=self.text["limits_ok" if passed else "limits_fail"], use=number(use, 0), section=section,
                drop=drop),
            "VOC_USE_PCT": number(use, 0),
        }

    def _current_factor(self, conditions):
        """The factor of the design current, with the rear-side gain of a bifacial module when it is declared."""
        factor = latex(compact(conditions["current_factor"]))
        gain = self.p.cable.bifacial_gain_pct
        return f"{factor} \\cdot {latex(compact(1 + gain / 100))}" if gain else factor

    def _catalogue(self):
        sheet, unit, conditions = self.context.datasheet, self.context.unit, self.context.conditions
        electrical, inverter = self.context.electrical, self.inverter
        units = len(self.context.site.string_plan)
        names = dict(units=units, brand=unit["brand"], model=unit["model"])
        return {
            "MODULE_NAME": f"{sheet['brand']} {sheet['model']}", "PMAX": number(sheet["pmax_w"], 0),
            "VMP": number(sheet["vmp_v"], 1), "IMP": number(sheet["imp_a"]), "VOC": number(sheet["voc_v"], 1),
            "ISC": number(sheet["isc_a"]), "G_PMAX": number(sheet["g_pmax_pct"]),
            "G_VOC": number(sheet["g_voc_pct"]), "FUSE": number(sheet["series_fuse_a"], 0),
            "SYSTEM_V": grouped(sheet["max_voltage_v"]), "T_MAX": compact(conditions["ambient_max_c"]),
            "T_MIN": compact(conditions["ambient_min_c"]), "CURRENT_FACTOR": self._current_factor(conditions),
            "T_CELL": number(electrical["tc_max"], 1), "VOC_COLD": number(electrical["voc_cold"], 1),
            "VMP_COLD": number(electrical["vmp_cold"], 1), "VMP_HOT": number(electrical["vmp_hot"], 1),
            "INVERTER_SENTENCE": self._say("inverter_sentence", **names),
            "INVERTER_NAME": self._say("inverter_name", **names),
            "INVERTERS_SHORT": self._say("inverters_short", **names),
            "VDC_MAX": number(inverter.vdc_max_v, 0), "MPPT_LOW": number(inverter.mppt_min_v, 0),
            "MPPT_HIGH": number(inverter.mppt_max_v, 0), "VFULL": number(inverter.vfull_min_v, 0),
            "MPPT_COUNT": str(inverter.mppt_count), "STRINGS_PER_MPPT": str(inverter.strings_per_mppt),
            "MPPT_USED": str(max(c.mppt for c in self.study.channels)),
            "INV_I_MPPT": number(inverter.mppt_current_a, 0), "INV_ISC_MPPT": number(inverter.mppt_isc_a, 0),
            "INV_PDC_MAX": number(unit["pdc_max_kw"], 0),
        }

    def _wiring(self):
        """Paragraph of the leapfrog wiring; empty for strings wired one module after the other."""
        if getattr(self.p.cable, "bypass", None) is not None:
            return self._bypass()
        per_module = self.p.cable.leapfrog_extra_m
        if per_module is None:
            return ""
        said = read_json(Path(__file__).parent / f"words.{language.current()}.json")["leapfrog"]
        extra = domain.extra_length(self.context.site, self.p.cable, self.p.position.height_m)
        return said.replace("@@EXTRA@@", number(extra, 1)).replace("@@PER_MODULE@@", number(per_module, 1))

    def _bypass(self):
        """Paragraphs of the strings wired in groups with bypass boxes (CHG-247)."""
        box, found, study = self.p.cable.bypass, self.study.bypass, self.study
        values = dict(switch=compact(box.switch_rating_a), fuse=compact(box.fuse_rating_a),
                      design=number(study.design_current_a), series=compact(self.module.series_fuse_a),
                      left=found.least_left, fall=number(found.voltage_fall_pct, 0), minimum=study.limits.min_mppt)
        checks = {key: self._say(f"bypass_{key}_{'ok' if ok else 'fail'}", **values)
                  for key, ok in (("switch", found.switch_ok), ("fuse", found.fuse_ok), ("outage", found.outage_ok))}
        extra = domain.extra_length(self.context.site, self.p.cable, self.p.position.height_m)
        return self._say("bypass", per_group=box.modules_per_group, groups=found.groups, extension=compact(box.extension_m_per_group),
                         extension_total=number(found.extension_m, 0), extra=number(extra, 1), source=box.source,
                         switch_check=checks["switch"], fuse_check=checks["fuse"], outage=checks["outage"],
                         fuses=found.fuses, boxes=found.boxes, fuse_w=number(box.fuse_loss_w, 1),
                         switch_w=number(box.switch_loss_w, 1), loss=number(found.loss_pct), cable_loss=number(study.cable_loss_pct),
                         **{k: v for k, v in values.items() if k in ("switch", "fuse")})

    def markers(self):
        study, cable, bounds = self.study, self.p.cable, self.study.limits
        count = self.context.module_count
        own = [s for s in study.strings if s.inverter == 1]
        values = {
            "WIRING": self._wiring(),
            "N": str(count), "KWP": number(count * self.module.pmax_w / 1000), "LENGTHS": self.lengths,
            "PLAN": self.plan, "NMAX": str(self.longest), "NMIN": str(self.shortest),
            "STRING_COUNT": str(len(study.strings)), "N_MAX": str(bounds.maximum),
            "N_MAX_VOLTAGE": str(bounds.max_by_voltage), "N_MAX_MPPT": str(bounds.max_by_mppt),
            "N_MIN_FULL": str(bounds.min_full_load), "N_MIN_MPPT": str(bounds.min_mppt),
            "RHO": number(domain.hot_resistivity(cable), 4), "RHO20": number(cable.resistivity, 4), "CONDUCTOR_TEMP": compact(cable.resistance_temperature_c),
            "ISC_DESIGN": number(study.design_current_a), "SECTION": self._sections(),
            "WORST_DROP": number(study.drop_max_pct), "DV_MAX": number(cable.max_drop_pct, 1), "DROP_SOURCE": cable.max_drop_source, "LOSS": number(study.loss_pct),
            "BONDING_SECTION": compact(cable.bonding_section_mm2),
            "INVERTER_HEIGHT": compact(self.p.position.height_m),
            "INVERTER_LOCATION": self.p.position.description[0].upper() + self.p.position.description[1:],
            "STRUCTURE_LENGTH": number(self.context.site.structure_length_m, 0),
            "PITCH": number(self.context.site.pitch_m, 3), "INVERTER_X": number(study.inverter_x_m, 0),
            "LAST_FIRST_INVERTER": str(own[-1].last), "NEXT_INVERTER": str(own[-1].last + 1),
            "STRING_VOC_COLD": grouped(self.longest * self.module.voc_cold_v),
        }
        for part in (self._catalogue(), self._tables(), self._placement(), self._comments()):
            values.update(part)
        return values
