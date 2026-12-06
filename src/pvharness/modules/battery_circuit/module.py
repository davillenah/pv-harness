"""Plugin facade of the battery circuit."""
from dataclasses import asdict
from pathlib import Path

from pvharness.contracts.envelope import Output
from pvharness.core import language
from pvharness.core.formatting import compact, number
from pvharness.core.module import Module
from pvharness.core.storage import read_json
from pvharness.modules.battery_circuit import domain, parameters


def _words():
    return read_json(Path(__file__).parent / f"words.{language.current()}.json")


class BatteryCircuitModule(Module):
    def parse(self, raw):
        return parameters.parse(raw)

    def compute(self, p, requirements):
        inverter, dc = requirements["storage.inverter_power"], requirements["layout.dc_power"]
        return domain.run(p, inverter, dc), inverter, dc, requirements["storage.demand"]["surge_kw"]

    def outputs(self, p, results):
        study = results[0]
        found = [Output("battery.current", study.discharge_a, "A"),
                 Output("battery.protection", study.protection_a, "A"),
                 Output("battery.controller_current", study.controller_a, "A")]
        if study.cable_ok:
            found.append(Output("battery.cable", study.section_mm2, "mm2"))
        return found

    def markers(self, p, results):
        study, inverter, dc, _ = results
        words = _words()
        return {"VOLTAGE": compact(p.nominal_voltage_v), "MIN_VOLTAGE": compact(p.minimum_voltage_v),
                "INVERTER_KW": number(inverter), "KWP": number(dc), "LENGTH": compact(p.length_m),
                "LIMIT": compact(p.max_drop_pct), "DISCHARGE": number(study.discharge_a, 1),
                "CONTROLLER": number(study.controller_a, 1), "PROTECTION": compact(study.protection_a),
                "SECTION": compact(study.section_mm2), "AMPACITY": compact(study.ampacity_a),
                "DROP": number(study.drop_pct), "RESULT": words["yes" if study.cable_ok else "no"],
                "CONCLUSION": words["adopted" if study.cable_ok else "rejected"].format(
                    protection=compact(study.protection_a), section=compact(study.section_mm2))}

    def serialize(self, p, results):
        return asdict(results[0])

    def blockers(self, p, results):
        words = _words()
        study, surge = results[0], results[3]
        found = [] if study.cable_ok else [words["cable"]]
        values = dict(surge=number(surge), rating=number(p.inverter_surge_kw or 0))
        if p.inverter_surge_kw is None and surge > results[1]:
            found.append(words["surge_unknown"].format(**values))
        elif p.inverter_surge_kw is not None and surge > p.inverter_surge_kw:
            found.append(words["surge_short"].format(**values))
        return found + [words["scope"]]
