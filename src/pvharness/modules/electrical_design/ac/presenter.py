"""Spanish texts of the report. Phrases that carry project wording come from the inputs."""
from pathlib import Path

from pvharness.core import language
from pvharness.core.formatting import compact, number, power_kw
from pvharness.core.storage import read_json
from pvharness.modules.electrical_design.ac import checks
from pvharness.shared import export_limit, phrases


def _isolation(units):
    words = read_json(Path(__file__).parent / f"words.{language.current()}.json")
    return words[{1: "one", 2: "two"}.get(units, "many")]


def _in_math(value):
    """A number inside a formula: the decimal comma of a language needs braces so that it is not a separator."""
    return compact(value).replace(",", "{,}")


def _words(key):
    return read_json(Path(__file__).parent / f"words.{language.current()}.json")[key]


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
                    units=context.source.units, ac=power_kw(context.ac_power_kw),
                    load=power_kw(context.source.load_kw), icc=compact(p.protection.short_circuit_ka),
                    earthing=context.earthing_system, voltage=compact(p.nominal_voltage_v),
                    current=number(study.load_current_a, 0),
                    efficiency=compact(round(context.source.load_efficiency * 100, 1)),
                    pf=number(context.source.load_power_factor),
                    ct="–" if study.ct_primary_a is None else f"{study.ct_primary_a:g}/{p.metering.ct_secondary_a:g}",
                    ct_count=phrases.by_phases(__file__, context.source.phases)["CT_COUNT"])  # same count as the table

    def _board(self, common):
        """How the feeders end: in this project's generation board, or each at its own breaker inside another
        project's board (CHG-247)."""
        if self.p.board is None:
            return self._say("board", **common)
        return _words("board_external").format(board=self.p.board, **common)

    def _generation_board(self):
        return _words("generation_board") if self.p.board is None else _words("board_named").format(board=self.p.board)

    def _metering(self, common):
        """The meter of the service entrance, or why there is none when the installation has no export control."""
        if self.study.ct_primary_a is None:
            return _words("no_metering").format(**common)
        return self._say("metering", **common) + checks.export_metering(self.context.source, self.study.load_current_a)

    def _ampacity_note(self):
        """How the ampacity is built, when it comes from the stored tables; nothing when the project declares it."""
        parts, feeder = self.study.ampacity_parts, self.p.feeder
        sun = _words("sun_factor").format(factor=number(feeder.sun_factor)) if feeder.sun_exposed else ""
        if parts is None:
            return _words("sun_declared").format(factor=number(feeder.sun_factor)) if feeder.sun_exposed else ""
        how = feeder.install
        return _words("ampacity_note").replace("{sun}", sun).format(base=compact(parts[0]), ambient=compact(how.ambient_c),
                                              kt=number(parts[1]), kg=number(parts[2]), circuits=how.circuits,
                                              method=how.method, insulation=how.insulation,
                                              arrangement=_words(f"arrangement_{how.arrangement}"))

    def _overload(self):
        study, protection = self.study, self.p.protection
        return _words("overload").format(k2=_in_math(protection.conventional_current_factor),
                                         i2=number(study.i2_a, 1), k=_in_math(protection.overload_limit_factor),
                                         limit=number(study.i2_limit_a, 1),
                                         result=self.text["yes" if study.i2_a <= study.i2_limit_a else "no"])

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
            "DROP_SOURCE": p.feeder.max_drop_source, "LOSS": number(study.loss_pct), "AMPACITY_NOTE": self._ampacity_note(), "OVERLOAD": self._overload(),
            "OVERLOAD_FACTOR": _in_math(p.protection.overload_limit_factor), "OVERLOAD_SOURCE": p.protection.overload_source,
            "I2": number(study.i2_a, 1), "I2_LIMIT": number(study.i2_limit_a, 1),
            "BREAKER": common["breaker"], "CURVE": p.protection.curve,
            "COORDINATION": self.text["yes" if study.coordinated else "no"],
            "DV_V": number(study.drop_v), "DV_PCT": number(study.drop_pct), "DV_LIMIT": common["limit"],
            "DROP_RESULT": self.text["yes" if study.drop_ok else "no"],
            "FEEDER_COMMENT": self._say("feeder_ok" if study.drop_ok else "feeder_fail", **common),
            "BOARD_CONNECTION": self._board(common), "GENERATION_BOARD": self._generation_board(), "EARTHING": context.earthing_system,
            "ICC": common["icc"],
            "ICC_FACTOR": compact(p.protection.inverter_fault_factor), "METERING": self._metering(common),
            "CT": common["ct"], "ISOLATION": _isolation(context.source.units), "LINE_VOLTAGE": compact(context.source.line_voltage_v),
            "INVERTER_HEIGHT": compact(context.inverter_height_m),
            "CONCLUSION": self._say("conclusion_ok" if passed else "conclusion_fail", **common),
        }
        return values
