"""Presenter: grid connection study -> text of every template marker."""
from pathlib import Path

from pvharness.core import language
from pvharness.core.formatting import number
from pvharness.core.storage import read_json


def words():
    """Generic wording of the study in its language."""
    return read_json(Path(__file__).parent / f"words.{language.current()}.json")


class Presenter:
    def __init__(self, parameters, results):
        self.p, self.profile, self.s, self.w = parameters, results.profile, results.study, words()

    def _verdicts(self):
        s, p, w = self.s, self.p, self.w
        rise = w["rise_ok" if s.rise_ok else "rise_fails"].format(rise=number(s.rise_pct, 2),
                                                                     limit=number(p.rise_limit_pct, 1))
        if not p.min_ratio:
            ratio = w["ratio_free"].format(ratio=number(s.ratio, 1))
        else:
            ratio = w["ratio_ok" if s.ratio_ok else "ratio_fails"].format(ratio=number(s.ratio, 1),
                                                                         limit=number(p.min_ratio, 1))
        return rise, ratio

    def markers(self):
        s, p = self.s, self.p
        rise, ratio = self._verdicts()
        limited = self.profile.get("export_limit_kw") is not None
        return {
            "VOLTAGE": number(s.voltage_v, 0), "RATED_KW": number(s.rated_kw, 1), "EXPORT_KW": number(s.export_kw, 1),
            "EXPORT_BASIS": self.w["export_limited" if limited else "export_full"],
            "IK": number(p.short_circuit_ka, 2), "XR": number(p.x_over_r, 2), "NETWORK_SOURCE": p.network_source,
            "PF": number(p.power_factor, 2), "MODE": self.w["mode"][p.reactive_mode],
            "RISE_LIMIT": number(p.rise_limit_pct, 1),
            "MIN_RATIO": number(p.min_ratio, 1) if p.min_ratio else self.w["no_minimum"],
            "LIMITS_SOURCE": p.limits_source, "SK": number(s.short_circuit_mva, 3), "R": number(s.resistance_ohm, 4),
            "X": number(s.reactance_ohm, 4), "Q": number(s.reactive_kvar, 1), "RATIO": number(s.ratio, 1),
            "RISE": number(s.rise_pct, 2), "RISE_VERDICT": rise, "RATIO_VERDICT": ratio,
        }
