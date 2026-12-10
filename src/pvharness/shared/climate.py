"""Koppen-Geiger climate classification from monthly mean temperature and precipitation. Pure: no files, no wording.

Criteria of Peel, Finlayson and McMahon (2007), "Updated world map of the Koppen-Geiger climate classification",
Hydrol. Earth Syst. Sci. 11, 1633-1644, Table 1, p. 1636 (knowledge/research R-068). Temperatures in C, precipitation
in mm; ``Pthreshold`` is in cm, hence the factor 10 against ``MAP``. Summer (winter) is the warmer (cooler) of the
six-month periods ONDJFM and AMJJAS. Order of the groups: E first, then B, then A, C and D (Kottek et al. 2006 key,
secondary: R-081); the table itself makes E disjoint from A, C and D.
"""
from dataclasses import dataclass

from pvharness.core.errors import ParameterError

MONTHS = 12
ONDJFM = (9, 10, 11, 0, 1, 2)  # zero-based month indexes
AMJJAS = (3, 4, 5, 6, 7, 8)
WET_SHARE = 0.7


@dataclass(frozen=True)
class Indices:
    """The variables of Table 1."""
    mat: float
    map: float
    thot: float
    tcold: float
    tmon10: int
    pdry: float
    psdry: float
    pwdry: float
    pswet: float
    pwwet: float
    pthreshold: float


@dataclass(frozen=True)
class Climate:
    code: str  # e.g. "Cfa"
    indices: Indices


def indices(temperature_c, precipitation_mm):
    """The variables of Table 1 from twelve monthly means."""
    t, p = [float(v) for v in temperature_c], [float(v) for v in precipitation_mm]
    if len(t) != MONTHS or len(p) != MONTHS:
        raise ParameterError("the climate classification needs twelve monthly temperatures and precipitations")
    if min(p) < 0:
        raise ParameterError("a monthly precipitation cannot be negative")
    first, second = list(ONDJFM), list(AMJJAS)
    summer, winter = (first, second) if sum(t[i] for i in first) > sum(t[i] for i in second) else (second, first)
    mat, total = sum(t) / MONTHS, sum(p)
    if total > 0 and sum(p[i] for i in winter) >= WET_SHARE * total:
        threshold = 2 * mat
    elif total > 0 and sum(p[i] for i in summer) >= WET_SHARE * total:
        threshold = 2 * mat + 28
    else:
        threshold = 2 * mat + 14
    return Indices(mat=mat, map=total, thot=max(t), tcold=min(t), tmon10=sum(1 for v in t if v > 10),
                   pdry=min(p), psdry=min(p[i] for i in summer), pwdry=min(p[i] for i in winter),
                   pswet=max(p[i] for i in summer), pwwet=max(p[i] for i in winter), pthreshold=threshold)


def _polar(x):
    return "ET" if x.thot > 0 else "EF"


def _arid(x):
    return "B" + ("W" if x.map < 5 * x.pthreshold else "S") + ("h" if x.mat >= 18 else "k")


def _tropical(x):
    if x.pdry >= 60:
        return "Af"
    return "Am" if x.pdry >= 100 - x.map / 25 else "Aw"


def _temperate_or_cold(x):
    group = "C" if x.tcold > 0 else "D"
    if x.psdry < 40 and x.psdry < x.pwwet / 3:
        season = "s"
    elif x.pwdry < x.pswet / 10:
        season = "w"
    else:
        season = "f"
    if x.thot >= 22:
        summer = "a"
    elif x.tmon10 >= 4:
        summer = "b"
    elif group == "D" and x.tcold < -38:
        summer = "d"
    else:
        summer = "c"
    return group + season + summer


def classify(temperature_c, precipitation_mm):
    """The Koppen-Geiger type of a site and the variables that decided it."""
    x = indices(temperature_c, precipitation_mm)
    if x.thot < 10:
        code = _polar(x)
    elif x.map < 10 * x.pthreshold:
        code = _arid(x)
    elif x.tcold >= 18:
        code = _tropical(x)
    else:
        code = _temperate_or_cold(x)
    return Climate(code, x)
