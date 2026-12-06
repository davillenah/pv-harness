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
        return domain.run(p, inverter, dc), inverter, dc

    def outputs(self, p, results):
        study = results[0]
        return [Output("battery.current", study.discharge_a, "A"),
                Output("battery.protection", study.protection_a, "A"),
                Output("battery.cable", study.section_mm2, "mm2"),
                Output("battery.controller_current", study.controller_a, "A")]

    def markers(self, p, results):
        study, inverter, dc = results
        words = _words()
        return {"VOLTAGE": compact(p.nominal_voltage_v), "MIN_VOLTAGE": compact(p.minimum_voltage_v),
                "INVERTER_KW": number(inverter), "KWP": number(dc), "LENGTH": compact(p.length_m),
                "LIMIT": compact(p.max_drop_pct), "DISCHARGE": number(study.discharge_a, 1),
                "CONTROLLER": number(study.controller_a, 1), "PROTECTION": compact(study.protection_a),
                "SECTION": compact(study.section_mm2), "AMPACITY": compact(study.ampacity_a),
                "DROP": number(study.drop_pct), "RESULT": words["yes" if study.cable_ok else "no"]}

    def serialize(self, p, results):
        return asdict(results[0])

    def blockers(self, p, results):
        words = _words()
        return ([] if results[0].cable_ok else [words["cable"]]) + [words["scope"]]
