"""Spanish texts of the report. Phrases that carry project wording come from the inputs."""
import math
from pathlib import Path

from pvharness.core import language
from pvharness.core.formatting import compact, number
from pvharness.core.storage import read_json
from pvharness.modules.ac_design import checks, earthing
from pvharness.shared import export_limit, phrases


def _isolation(units):
    words = read_json(Path(__file__).parent / f"words.{language.current()}.json")
    return words[{1: "one", 2: "two"}.get(units, "many")]


class Presenter:
    def __init__(self, parameters, context, study):
        self.p, self.context, self.study = parameters, context, study
        self.text = parameters.text

    def _say(self, key, **values):
        return self.text[key].format(**values)

    def _common(self):
        p, study, context = self.p, self.study, self.context
        return dict(length=compact(p.feeder.length_m), drop=number(study.drop_pct),
                    limit=compact(p.feeder.max_drop_pct), section=compact(study.cable.section_mm2),
                    breaker=compact(study.breaker_a), main=compact(study.main_breaker_a),
                    units=context.source.units, ac=number(context.ac_power_kw, 0),
                    load=number(context.source.load_kw, 0), icc=compact(p.protection.short_circuit_ka),
                    earthing=p.earthing_system, voltage=compact(p.nominal_voltage_v),
                    current=number(study.load_current_a, 0),
                    efficiency=compact(round(context.source.load_efficiency * 100, 1)),
                    pf=number(context.source.load_power_factor),
                    ct=f"{study.ct_primary_a:g}/{p.metering.ct_secondary_a:g}")

    def markers(self):
        p, study, context = self.p, self.study, self.context
        common = self._common()
        passed = study.coordinated and study.drop_ok
        load = self._say("load", name=context.load["name"].lower(), power=common["load"])
        values = {
            **phrases.by_phases(__file__, context.source.phases),
            "GRID": context.grid["requirement"], "EXPORT_LIMIT": export_limit.statement(context.grid), "LOAD": load, "UNITS": str(context.source.units),
            "POWER": compact(context.unit["pac_nom_kw"]), "I_NOM": number(context.source.iac_nom_a, 1),
            "I_MAX": number(context.source.iac_max_a, 1), "L": common["length"], "CONDUCTOR": p.feeder.conductor,
            "SECTION": common["section"], "R_TEMP": compact(p.feeder.resistance_temperature_c),
            "RESISTANCE": number(study.cable.resistance_ohm_km), "AMPACITY": compact(study.cable.ampacity_a),
            "BREAKER": common["breaker"], "CURVE": p.protection.curve,
            "COORDINATION": self.text["yes" if study.coordinated else "no"],
            "DV_V": number(study.drop_v), "DV_PCT": number(study.drop_pct), "DV_LIMIT": common["limit"],
            "DROP_RESULT": self.text["yes" if study.drop_ok else "no"],
            "FEEDER_COMMENT": self._say("feeder_ok" if study.drop_ok else "feeder_fail", **common),
            "BOARD_CONNECTION": self._say("board", **common), "EARTHING": p.earthing_system,
            "RCD_MA": compact(p.protection.rcd_ma), "RCD_A": compact(p.protection.rcd_ma / 1000),
            "TOUCH_V": compact(p.protection.touch_voltage_v),
            "RA_MAX": str(math.floor(study.max_earth_resistance_ohm)) if earthing.family(p.earthing_system) == "TT" else "–", "ICC": common["icc"],
            "ICC_FACTOR": compact(p.protection.inverter_fault_factor), "METERING": self._say("metering", **common) + checks.export_metering(context.source, study.load_current_a),
            "CT": common["ct"], "ISOLATION": _isolation(context.source.units), "LINE_VOLTAGE": compact(context.source.line_voltage_v),
            "INVERTER_HEIGHT": compact(context.inverter_height_m),
            "CONCLUSION": self._say("conclusion_ok" if passed else "conclusion_fail", **common),
        }
        return {**values, **earthing.markers(p.earthing_system, values)}
