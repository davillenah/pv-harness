"""Presenter: commissioning study -> text of every template marker."""
from pathlib import Path

from pvharness.core import language
from pvharness.core.formatting import bold, number, table_row
from pvharness.core.storage import read_json


def _table(headers, rows):
    lines = [table_row(*[bold(h) for h in headers]), "|" + "---|" * len(headers)]
    return "\n".join(lines + [table_row(*row) for row in rows])


class Presenter:
    @staticmethod
    def words():
        """Generic wording of the protocol in its language."""
        return read_json(Path(__file__).parent / f"words.{language.current()}.json")

    def __init__(self, parameters, results):
        self.p, self.r, self.study, self.w = parameters, results.requirements, results.study, self.words()

    def _strings(self):
        blank = self.w["blank"]
        rows = [[s.string, f"{s.inverter} / {s.mppt}", str(s.modules), number(s.voc_ref_v, 1),
                 f"{number(s.voc_low_v, 1)} – {number(s.voc_high_v, 1)}", number(s.isc_ref_a, 2),
                 f"{number(s.isc_low_a, 2)} – {number(s.isc_high_a, 2)}", blank, blank, blank]
                for s in self.study.strings]
        return _table(self.w["string_headers"], rows)

    def _insulation(self):
        rows = [[f"≤ {number(r.up_to_v, 0)}", number(r.test_voltage_v, 0), number(r.min_mohm, 2)]
                for r in self.p.insulation.rows]
        return _table(self.w["insulation_headers"], rows)

    def _applied(self):
        row = self.study.insulation
        if row is None:
            return self.w["no_row"].format(voltage=round(self.study.system_voltage_v))
        return self.w["applied"].format(test=number(row.test_voltage_v, 0), minimum=number(row.min_mohm, 2))

    def _insulation_record(self):
        blank, rows = self.w["blank"], []
        for s in self.study.strings:
            rows.append([s.string, blank, blank, blank])
        return _table(self.w["insulation_record_headers"], rows)

    def markers(self):
        sheet, unit, p = self.r["pv_module.datasheet"], self.r["inverter.unit"], self.p
        return {
            "MODULE": f"{sheet['brand']} {sheet['model']}", "VOC": number(sheet["voc_v"], 2),
            "ISC": number(sheet["isc_a"], 2), "G_VOC": number(sheet["g_voc_pct"], 3),
            "G_ISC": number(sheet["g_isc_pct"], 3), "INVERTER": f"{unit['brand']} {unit['model']}",
            "INVERTERS": str(self.r["inverter.units"]), "STRINGS": str(len(self.study.strings)),
            "EARTHING": str(self.r["earthing.system"]),
            "G_REF": number(p.reference.irradiance_wm2, 0), "T_REF": number(p.reference.cell_temperature_c, 1),
            "REF_SOURCE": p.reference.source, "TOL_VOC": number(p.tolerance.voc_pct, 1),
            "TOL_ISC": number(p.tolerance.isc_pct, 1), "TOL_SOURCE": p.tolerance.source,
            "SYSTEM_VOLTAGE": number(self.study.system_voltage_v, 1),
            "VOLTAGE_BASIS": self.w["basis"][p.insulation.basis].format(factor=number(p.insulation.factor, 2)),
            "INSULATION_SOURCE": p.insulation.source, "TABLE_INSULATION": self._insulation(),
            "INSULATION_APPLIED": self._applied(), "TABLE_STRINGS": self._strings(),
            "TABLE_INSULATION_RECORD": self._insulation_record(),
        }
