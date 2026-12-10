"""Risk of loss of human life R1 by lightning (IEC 62305-2) and separation distance of an external LPS (IEC 62305-3).

One zone covers the whole structure. R1 = RA + RB + RU + RV, the components the standard takes for a structure without
risk of explosion and whose internal systems do not endanger life (the flow of IEC 62305-2 Figure 2):

    ND = NG · AD · CD · 10⁻⁶,  AD = L·W + 2·(3H)·(L + W) + π·(3H)²
    NL = NG · AL · CI · CE · CT · 10⁻⁶,  AL = 40 · LL
    RA = ND · PTA · PB · LA         RB = ND · PB · LB
    RU = NL · PTU · PEB · PLD · CLD · LU     RV = NL · PEB · PLD · CLD · LV
    LA = LU = rt · LT · f            LB = LV = rp · rf · hz · LF · f

with f = (nz / nt) · (tz / 8760) the share of persons and time. Separation distance s = ki · kc / km · l.
Every factor is chosen from the tables of ``lightning_sets.json``, kept with their (secondary) source.
"""
import math
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from pvharness.core.errors import ParameterError
from pvharness.core.storage import read_json

DATA = Path(__file__).with_name("lightning_sets.json")


@lru_cache(maxsize=1)
def sets():
    return read_json(DATA)


def factor(table, key):
    """Value of a factor chosen by its key; an unknown key is refused with the keys allowed."""
    found = sets()[table]
    if key not in found:
        raise ParameterError(f"lightning: {key!r} is not one of {', '.join(found)} ({table})")
    return found[key]


def product(table, keys):
    """Several protection measures together: the product of their values."""
    return math.prod(factor(table, key) for key in keys)


def pld(shield, withstand_kv):
    table = sets()["line_pld"]
    if shield not in table or shield == "withstand_kv":
        raise ParameterError(f"lightning: line shield {shield!r} is not one of "
                             f"{', '.join(k for k in table if k != 'withstand_kv')}")
    if withstand_kv not in table["withstand_kv"]:
        raise ParameterError(f"lightning: withstand voltage {withstand_kv} kV is not one of {table['withstand_kv']}")
    return table[shield][table["withstand_kv"].index(withstand_kv)]


def collection_area(length_m, width_m, height_m):
    """Equivalent collection area AD of an isolated rectangular structure, m²."""
    return length_m * width_m + 2 * 3 * height_m * (length_m + width_m) + math.pi * (3 * height_m) ** 2


@dataclass(frozen=True)
class Risk:
    ad_m2: float
    nd: float
    nl: float
    ra: float
    rb: float
    ru: float
    rv: float

    @property
    def r1(self):
        return self.ra + self.rb + self.ru + self.rv


def risk(d):
    """R1 from the chosen keys and the declared quantities of a Declared."""
    ad = collection_area(d.length_m, d.width_m, d.height_m)
    nd = d.flash_density * ad * factor("location_cd", d.location) * 1e-6
    nl = (d.flash_density * 40 * d.line_length_m * factor("installation_ci", d.line_installation)
          * factor("environment_ce", d.environment) * factor("line_type_ct", d.line_type) * 1e-6)
    pb = factor("lps_pb", d.lps)
    peb, cld = factor("bonding_peb", d.bonding), factor("line_cld", d.line_connection)
    line = pld(d.line_shield, d.withstand_kv)
    la = factor("surface_rt", d.surface) * sets()["loss_lt"] * d.occupancy
    lb = (factor("fire_measures_rp", d.fire_measures) * factor("fire_risk_rf", d.fire_risk)
          * factor("special_hz", d.special_hazard) * factor("structure_lf", d.structure_type) * d.occupancy)
    return Risk(ad, nd, nl, nd * product("touch_pta", d.touch) * pb * la, nd * pb * lb,
                nl * product("touch_line_ptu", d.touch_line) * peb * line * cld * la, nl * peb * line * cld * lb)


def separation(lps_class, down_conductors, material, length_m):
    """Separation distance s = ki · kc / km · l, m (simplified kc by the number of down conductors)."""
    kc = factor("down_conductors_kc", str(min(down_conductors, 3)))
    return factor("induction_ki", lps_class) * kc / factor("material_km", material) * length_m


def tolerable_r1():
    return sets()["tolerable_r1"]
