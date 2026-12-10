"""Wind on ground mounted fixed tilt arrays, CIRSOC 102-2025 article 4.5.5, and the strength combinations of Appendix B.

    Fn = qh · (±GCgn) · A        Mc = qh · (±GCgm) · A · Lc        (4.5-8, 4.5-9)
    GCgn = GCgn,static + GCgn,dynamic,  GCgm likewise                (4.5-10, 4.5-11)
    Ns = n · Lc / V                                                   (4.5-12)

The static coefficients are straight lines on a logarithmic area axis between 1 and 500 m² (figure 4.5-10), for tilts
of 0 to 5° and 15 to 60°, interpolated linearly between 5 and 15°. The dynamic ones depend on Ns, linearly between
the printed points, for areas up to A1 = min(4 Lc², 50 m²) and from A2 = min(15 Lc², 100 m²), interpolated linearly
in between, for 1 % damping; another damping β ≤ 0.05 multiplies them by √(0.01 / β) (figure 4.5-11). Zone 2 is the
perimeter: three rows across the array and dp = min(4 Lc, 9 m) from the row ends (figure 4.5-9).

The strength combinations with wind of Appendix B are applied normal to the plane, per unit of plane area:
1.2 D + 1.6 S + 0.5 W, 1.2 D + 1.0 W + 0.5 S and 0.9 D + 1.0 W, W acting towards or away from the plane, with D the dead load and S the snow load (taken
per horizontal area, so S · cos² ω normal to the plane); live loads do not act on a ground mounted array.
"""
import math
from dataclasses import dataclass

from pvharness.modules.ground_wind.code_data import code
from pvharness.shared import velocity_pressure

ZONES = (1, 2)
GRAVITY = 9.80665


@dataclass(frozen=True)
class Geometry:
    tilt_deg: float
    chord_m: float
    mean_height_m: float
    row_spacing_m: float
    row_length_m: float
    rows: int
    gap_m: float
    opening_m: float
    blockage_pct: float


@dataclass(frozen=True)
class Limit:
    key: str
    value: float
    low: float
    high: float

    @property
    def ok(self):
        return (self.low is None or self.value >= self.low - 1e-9) and (self.high is None or self.value <= self.high + 1e-9)


@dataclass(frozen=True)
class Element:
    name: str
    area_m2: float
    gcn: dict  # zone -> (static, dynamic)
    gcm: dict
    fn_kn: dict  # zone -> design normal force magnitude
    mc_knm: dict
    combinations_kpa: dict  # combination -> (downward, upward) normal pressure, zone 2


@dataclass(frozen=True)
class Study:
    kz: float
    ke: float
    qh_pa: float
    ns: float
    damping_factor: float
    a1_m2: float
    a2_m2: float
    limits: tuple
    interior: bool
    edge_length_m: float
    dead_kpa: float
    snow_kpa: float
    elements: tuple

    @property
    def inside(self):
        return all(limit.ok for limit in self.limits)


def limits(g):
    """The validity limits of article 4.5.5 for this geometry."""
    lim = code()["limits"]
    clear = g.row_spacing_m - g.chord_m * math.cos(math.radians(g.tilt_deg))
    return (Limit("chord", g.chord_m, *lim["chord_m"]),
            Limit("row_length", g.row_length_m / g.chord_m, lim["row_length_ratio_min"], None),
            Limit("tilt", g.tilt_deg, *lim["tilt_deg"]),
            Limit("height", g.mean_height_m / g.chord_m, *lim["height_ratio"]),
            Limit("spacing", g.chord_m / g.row_spacing_m, *lim["chord_spacing_ratio"]),
            Limit("gap", g.gap_m / g.chord_m, None, lim["gap_ratio_max"]),
            Limit("opening", g.opening_m / g.chord_m, None, lim["opening_ratio_max"]),
            Limit("clear", clear / g.row_spacing_m, None, lim["clear_spacing_ratio_max"]),
            Limit("rows", g.rows, lim["rows_min"], None),
            Limit("blockage", g.blockage_pct, None, lim["blockage_pct_max"]))


def _log_line(rows, area, zone):
    (a1, *v1), (a2, *v2) = rows
    share = (math.log10(min(max(area, a1), a2)) - math.log10(a1)) / (math.log10(a2) - math.log10(a1))
    return v1[zone - 1] + (v2[zone - 1] - v1[zone - 1]) * share


def static(kind, zone, tilt, area):
    data = code()["static"]
    tables = data["tables"][kind]
    flat, steep = (_log_line(tables[band], area, zone) for band in ("omega_0_to_5", "omega_15_to_60"))
    if tilt <= data["flat_deg"]:
        return flat
    if tilt >= data["steep_deg"]:
        return steep
    return flat + (steep - flat) * (tilt - data["flat_deg"]) / (data["steep_deg"] - data["flat_deg"])


def _by_ns(rows, ns, zone):
    ns = min(max(ns, rows[0][0]), rows[-1][0])
    for (x1, *v1), (x2, *v2) in zip(rows, rows[1:]):
        if x1 <= ns <= x2:
            return v1[zone - 1] + (v2[zone - 1] - v1[zone - 1]) * ((ns - x1) / (x2 - x1) if x2 > x1 else 0)
    return rows[-1][zone]


def reference_areas(chord_m):
    d = code()["dynamic"]
    return (min(d["a1"]["chords2"] * chord_m ** 2, d["a1"]["max_m2"]),
            min(d["a2"]["chords2"] * chord_m ** 2, d["a2"]["max_m2"]))


def dynamic(kind, zone, tilt, area, ns, chord_m, damping_factor):
    data = code()["dynamic"]
    tables = data["tables"][kind]["omega_below_15" if tilt < data["steep_deg"] else "omega_15_to_60"]
    small, large = _by_ns(tables["le_A1"], ns, zone), _by_ns(tables["ge_A2"], ns, zone)
    a1, a2 = reference_areas(chord_m)
    if area <= a1:
        value = small
    elif area >= a2:
        value = large
    else:
        value = small + (large - small) * (area - a1) / (a2 - a1)
    return value * damping_factor


def damping_factor(damping):
    return math.sqrt(code()["dynamic"]["reference_damping"] / damping)


def combinations(dead_kpa, snow_kpa, wind_kpa, tilt_deg):
    """Normal pressure on the plane, kPa, positive towards it: (downward with W pressing, upward with W lifting)."""
    c = math.cos(math.radians(tilt_deg))
    found = {}
    for name, f in code()["combinations"].items():
        gravity = f["D"] * dead_kpa * c + f["S"] * snow_kpa * c * c
        found[name] = (gravity + f["W"] * wind_kpa, gravity - f["W"] * wind_kpa)
    return found


def element(name, area, g, qh_pa, ns, factor, dead_kpa, snow_kpa):
    gcn = {z: (static("GCgn", z, g.tilt_deg, area), dynamic("GCgn", z, g.tilt_deg, area, ns, g.chord_m, factor))
           for z in ZONES}
    gcm = {z: (static("GCgm", z, g.tilt_deg, area), dynamic("GCgm", z, g.tilt_deg, area, ns, g.chord_m, factor))
           for z in ZONES}
    fn = {z: qh_pa * sum(gcn[z]) * area / 1000 for z in ZONES}
    mc = {z: qh_pa * sum(gcm[z]) * area * g.chord_m / 1000 for z in ZONES}
    wind_kpa = qh_pa * sum(gcn[2]) / 1000
    return Element(name, area, gcn, gcm, fn, mc, combinations(dead_kpa, snow_kpa, wind_kpa, g.tilt_deg))


@dataclass(frozen=True)
class ProfileCheck:
    line_kn_m: float  # design line load, strength combinations
    service_kn_m: float  # characteristic line load for the deflection
    moment_knm: float
    shear_kn: float
    moment_rd_knm: float
    shear_rd_kn: float
    deflection_mm: float
    deflection_limit_mm: float

    @property
    def ok(self):
        return (self.moment_knm <= self.moment_rd_knm and self.shear_kn <= self.shear_rd_kn
                and self.deflection_mm <= self.deflection_limit_mm)


def profile_check(profile, span_m, chord_m, design_kpa, service_kpa):
    """Simply supported span between two supports, the safe side of a continuous rail: M = w L² / 8, V = w L / 2,
    δ = 5 w L⁴ / (384 E I); resistances M_Rd = W fy / γM0 and V_Rd = Av (fy / √3) / γM0 (EN 1993-1-1 6.2.5 and 6.2.6,
    secondary source R-048). The line load is the plane pressure over the chord shared by the profiles of a row."""
    width = chord_m / profile.per_row
    w, ws = design_kpa * width, service_kpa * width
    moment_rd = profile.section_modulus_cm3 * 1e-6 * profile.yield_mpa * 1e3 / profile.partial_factor
    shear_rd = profile.shear_area_cm2 * 1e-4 * profile.yield_mpa * 1e3 / math.sqrt(3) / profile.partial_factor
    deflection = 5 * ws * span_m ** 4 / (384 * profile.elastic_modulus_mpa * 1e3 * profile.inertia_cm4 * 1e-8) * 1000
    return ProfileCheck(w, ws, w * span_m ** 2 / 8, w * span_m / 2, moment_rd, shear_rd, deflection,
                        span_m * 1000 / profile.deflection_ratio)


def service_pressure(dead_kpa, snow_kpa, wind_kpa, tilt_deg):
    """Largest characteristic normal pressure, either sign: D + W, D − W and D + S."""
    c = math.cos(math.radians(tilt_deg))
    dead = dead_kpa * c
    return max(abs(dead + wind_kpa), abs(dead - wind_kpa), dead + snow_kpa * c * c)


def clamp_tension(module_area_m2, suction_kpa, clamps):
    """Net suction on one module shared equally by its clamps (equilibrium; R-049)."""
    return suction_kpa * module_area_m2 / clamps


@dataclass(frozen=True)
class SupportActions:
    vertical_kn: float  # vertical component of the zone 2 normal force, wind alone
    horizontal_kn: float  # horizontal design action, not less than the minimum share of the vertical one
    uplift_kn: float  # net normal tension of 0.9 D + 1.0 W, signed: negative when the support stays pressed
    moment_knm: float  # zone 2 moment about the centre of the panel, factor of W in 0.9 D + 1.0 W


def support_actions(element, tilt_deg):
    """Design actions of one support (art. 4.5.5 and the combinations of Appendix B)."""
    beta = math.radians(tilt_deg)
    vertical = element.fn_kn[2] * math.cos(beta)
    horizontal = max(element.fn_kn[2] * math.sin(beta), code()["horizontal_share_min"] * vertical)
    w = code()["combinations"]["3"]["W"]
    return SupportActions(vertical, horizontal, -element.combinations_kpa["3"][1] * element.area_m2,
                          w * element.mc_knm[2])


@dataclass(frozen=True)
class FoundationActions:
    tension_kn: float
    lateral_kn: float


def foundation_actions(support, per_support, post_spacing_m=None):
    """Actions on one foundation. One post takes the whole support; two posts share the net tension and the
    horizontal action equally and take the moment as a couple of vertical forces at their spacing (statics)."""
    if per_support == 1:
        return FoundationActions(max(0.0, support.uplift_kn), support.horizontal_kn)
    return FoundationActions(max(0.0, support.uplift_kn / 2 + support.moment_knm / post_spacing_m),
                             support.horizontal_kn / 2)


def zone_checks(actions, zones):
    """Each zone of foundation tests against the actions on one foundation; None where the test is not declared."""
    found = []
    for z in zones:
        tension, lateral = z["tension"]["test_kn"], z["lateral"]["test_kn"]
        found.append(dict(name=z["name"], tension_test_kn=tension, lateral_test_kn=lateral,
                          tension_ok=None if tension is None else actions.tension_kn <= tension,
                          lateral_ok=None if lateral is None else actions.lateral_kn <= lateral))
    return found


def run(climate, g, dynamics, loads, elements):
    """climate: speed_m_s, exposure, kzt, kd, altitude_m; dynamics: frequency_hz, damping; loads: dead_kpa, snow_kpa;
    elements: (name, area m²)."""
    kz = velocity_pressure.exposure_coefficient(climate.exposure, g.mean_height_m)
    ke = velocity_pressure.elevation_factor(climate.altitude_m)
    qh = velocity_pressure.velocity_pressure(climate.speed_m_s, kz, climate.kzt, climate.kd, ke)
    ns = dynamics.frequency_hz * g.chord_m / climate.speed_m_s
    factor = damping_factor(dynamics.damping)
    zones = code()["zones"]
    interior = (g.rows > 2 * zones["edge_rows"] and g.chord_m / g.row_spacing_m >= zones["all_edge_below_chord_spacing"]
                and climate.kzt <= 1)
    edge = min(zones["edge_length_chords"] * g.chord_m, zones["edge_length_max_m"])
    a1, a2 = reference_areas(g.chord_m)
    found = tuple(element(name, area, g, qh, ns, factor, loads.dead_kpa, loads.snow_kpa) for name, area in elements)
    return Study(kz, ke, qh, ns, factor, a1, a2, limits(g), interior, edge, loads.dead_kpa, loads.snow_kpa, found)
