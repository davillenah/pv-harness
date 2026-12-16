"""Presenter: capacity test and monitoring -> text of every template marker."""
from pathlib import Path

from pvharness.core import language
from pvharness.core.formatting import bold, number, table_row
from pvharness.core.storage import read_json


def words():
    """Generic wording of the document in its language."""
    return read_json(Path(__file__).parent / f"words.{language.current()}.json")


def _table(headers, rows):
    lines = [table_row(*[bold(h) for h in headers]), "|" + "---|" * len(headers)]
    return "\n".join(lines + [table_row(*row) for row in rows])


class Presenter:
    def __init__(self, parameters, results):
        self.p, self.d, self.s, self.w = parameters, results.design, results.study, words()

    def markers(self):
        p, d, s, w = self.p, self.d, self.s, self.w
        rep, acc = p.reporting, p.acceptance
        sensors = _table(w["sensor_headers"], [[x.quantity, str(x.count), x.source] for x in s.sensors])
        return {
            "KWP": number(d["kwp"], 1), "AC_KW": number(d["ac_kw"], 1), "G_PMAX": number(d["g_pmax_pct"], 3),
            "NMOT": number(d["nmot_c"], 1), "NMOT_AMB": number(d["nmot_ambient_c"], 0),
            "NMOT_G": number(d["nmot_irradiance"], 0), "DC_LOSS": number(d["dc_loss_pct"], 2),
            "ETA": number(d["efficiency"] * 100, 1), "AC_LOSS": number(d["ac_loss_pct"], 2),
            "E_RC": number(rep.irradiance_wm2, 0), "T_RC": number(rep.ambient_c, 1), "RC_SOURCE": rep.source,
            "TOLERANCE": number(acc.tolerance_pct, 1), "DERATE": number(acc.test_derate_pct, 1),
            "MIN_G": number(acc.min_irradiance_wm2, 0), "DAYS": str(acc.days), "ACC_SOURCE": acc.source,
            "CLASS": p.accuracy_class, "CLASS_SOURCE": p.class_source,
            "CELL": number(s.cell_c, 1), "DC_KW": number(s.dc_kw, 1), "EXPECTED": number(s.expected_kw, 1),
            "ACCEPTANCE": number(s.acceptance_kw, 1),
            "LIMITED": w["limited"] if s.limited else w["not_limited"], "TABLE_SENSORS": sensors,
        }
