"""Wind pressures, resultants and module verification for a free monoslope surface. Pure functions.

The code gives strength level pressures. Every pressure and force of the study is the service equivalent, the
strength value divided by the service divisor; strength values are recovered by multiplying by it.
"""
import math
from dataclasses import dataclass

from pvharness.core.errors import SelectionError
from pvharness.modules.wind_action.parameters import LOCAL, ZONES

GRAVITY = 9.81
LOCAL_ZONES = LOCAL
MODULE_ZONES = ("A", "B")  # A interior, B edges, both for the area of a module; C is the area of a fastener
INTERIOR, EDGE, FASTENER = LOCAL


@dataclass(frozen=True)
class Array:
    """What the wind acts on, received from earlier studies."""

    tilt: float
    module_count: int
    total_area_m2: float
    chord_m: float
    projected_width_m: float
    pitch_m: float
    module_area_m2: float
    module_weight_kg: float
    rear_test_load_pa: object
    front_test_load_pa: object


@dataclass(frozen=True)
class Zone:
    cmax: float
    cmin0: float
    cmin1: float
    down_kpa: float
    suction0_kpa: float
    suction1_kpa: float

    @property
    def envelope_kpa(self):
        """Most negative net pressure of both blockage cases."""
        return min(self.suction0_kpa, self.suction1_kpa)


@dataclass(frozen=True)
class Capacity:
    """Module design capacities; ``None`` when the test load is unknown."""

    rear_kpa: object
    front_kpa: object
    suction_by_zone: dict
    down_max_kpa: float

    @property
    def interior_ok(self):
        return None if self.rear_kpa is None else self.suction_by_zone["A"] <= self.rear_kpa

    @property
    def edge_ok(self):
        return None if self.rear_kpa is None else self.suction_by_zone[EDGE] <= self.rear_kpa

    @property
    def front_ok(self):
        return None if self.front_kpa is None else self.down_max_kpa <= self.front_kpa

    @property
    def all_ok(self):
        return bool(self.interior_ok and self.edge_ok and self.front_ok)


@dataclass(frozen=True)
class Validity:
    """Whether the geometry is inside the range of the figures, and the zone width they use."""

    height_ratio: float
    inside: bool
    accepted: bool
    zone_width_m: float


@dataclass(frozen=True)
class Study:
    kz: float
    qh_n_m2: float
    zones: dict
    dead_load_kpa: float
    dead_load_kn: float
    uplift_kn: float
    uplift_open_kn: float
    downforce_kn: float
    friction_kn: float
    horizontal_kn: float
    line_uplift: float
    line_down: float
    moment_case: tuple
    minimum_horizontal_kn: float
    validity: Validity
    ke: float
    eccentricity_m: float
    overturning_knm_m: float
    reactions: tuple
    sensitivity: tuple
    exposure_q: dict
    capacity: Capacity


def exposure_coefficient(exposure, category, height_m):
    """Linear interpolation between the two tabulated heights."""
    (low, high), (k_low, k_high) = exposure.heights_m, exposure.categories[category]
    if not low <= height_m <= high:
        raise SelectionError(f"height {height_m} m is outside the exposure table ({low} to {high} m)")
    return k_low + (k_high - k_low) * (height_m - low) / (high - low)


def _bracket(table, tilt):
    angles = list(table)
    if not angles[0] <= tilt <= angles[-1]:
        raise SelectionError(f"tilt {tilt} deg is outside the coefficient table")
    high = next(a for a in angles if a >= tilt)
    low = next(a for a in reversed(angles) if a <= tilt)
    return low, high, 0 if high == low else (tilt - low) / (high - low)


def coefficients_at(table, tilt):
    """Rows of a coefficient table interpolated linearly in the tilt."""
    low, high, share = _bracket(table, tilt)
    return {key: tuple(a + (b - a) * share for a, b in zip(values, table[high][key]))
            for key, values in table[low].items()}


def global_cases(parameters, tilt):
    """Load cases of the main system; below the stated angle the flattest row applies without interpolation."""
    table, limit = parameters.global_cases, parameters.limits.global_flat_below_deg
    if tilt < limit:
        return dict(table[min(table)])
    return coefficients_at({a: row for a, row in table.items() if a >= limit}, tilt)


def global_coefficients(cases):
    """Largest downward and most negative mean of both halves, by flow condition."""
    means = {name: (w + lee) / 2 for name, (w, lee) in cases.items()}
    by_flow = lambda flow: min(v for name, v in means.items() if flow in name)
    return max(0.0, *means.values()), by_flow("clear"), by_flow("obstructed")


def ground_altitude_factor(climate):
    return math.exp(-climate.altitude_decay * climate.ground_altitude_m)


def velocity_pressure(parameters, category):
    """Strength level velocity pressure at the mean height of the plane."""
    c = parameters.climate
    height = parameters.structure_height_m + parameters.module_rise_m
    kz = exposure_coefficient(parameters.exposure, category, height)
    return kz, c.air_factor * kz * c.topography * c.directionality * ground_altitude_factor(c) * c.speed_m_s ** 2


def service_factor(parameters, qh):
    """Kilopascal of service pressure per unit of net coefficient."""
    return qh * parameters.climate.gust / 1000 / parameters.climate.service_divisor


def zone_pressures(parameters, qh, tilt):
    factor = service_factor(parameters, qh)
    coefficients = dict(G=global_coefficients(global_cases(parameters, tilt)),
                        **coefficients_at(parameters.coefficients, tilt))
    return {z: Zone(mx, mn0, mn1, factor * mx, factor * mn0, factor * mn1)
            for z, (mx, mn0, mn1) in ((z, coefficients[z]) for z in ZONES)}


def capacity_check(parameters, array, zones):
    def design(load):
        return None if load is None else load / parameters.fixing.safety_factor / 1000

    return Capacity(design(array.rear_test_load_pa), design(array.front_test_load_pa),
                    {z: -zones[z].envelope_kpa for z in ZONES},
                    max(zones[z].down_kpa for z in MODULE_ZONES))


def reactions(parameters, array, zones):
    """Service reaction per rail and support for several support spacings."""
    tributary = array.chord_m / parameters.fixing.rails_per_row
    rows = []
    for modules in parameters.fixing.support_spans_modules:
        span = modules * array.pitch_m
        area = tributary * span * parameters.fixing.continuity_factor
        rows.append(dict(s=span, interior_up=-zones[INTERIOR].envelope_kpa * area,
                         borde_up=-zones[EDGE].envelope_kpa * area, interior_dw=zones[INTERIOR].down_kpa * area,
                         borde_dw=zones[EDGE].down_kpa * area))
    return tuple(rows)


def sensitivity(parameters, qh):
    rows = []
    for tilt in parameters.coefficients:
        zones = zone_pressures(parameters, qh, tilt)
        rows.append(dict(theta=tilt, glob_up=-zones["G"].envelope_kpa, glob_dw=zones["G"].down_kpa,
                         loc_up=-min(zones[z].envelope_kpa for z in MODULE_ZONES),
                         loc_dw=max(zones[z].down_kpa for z in MODULE_ZONES)))
    return tuple(rows)


def overturning(parameters, array, qh):
    """Largest moment about the middle of the plane per metre, with the case that gives it.

    The two halves carry different pressures, each resultant a quarter of the chord away from the middle.
    """
    factor = service_factor(parameters, qh) * array.chord_m ** 2 / 8
    cases = global_cases(parameters, array.tilt)
    name = max(cases, key=lambda n: abs(cases[n][0] - cases[n][1]))
    windward, leeward = cases[name]
    moment = factor * abs(windward - leeward)
    force = service_factor(parameters, qh) * array.chord_m * abs(windward + leeward) / 2
    return moment, moment / force if force else 0.0, (name, windward, leeward)


def validity(parameters, array, length_m):
    limits = parameters.limits
    height = parameters.structure_height_m + parameters.module_rise_m
    ratio = height / array.projected_width_m
    least = min(length_m, array.projected_width_m)
    of_dimension, of_height, floor_fraction, floor_m = limits.zone_width
    width = max(min(of_dimension * least, of_height * height), floor_fraction * least, floor_m)
    low, high = limits.height_ratio
    return Validity(ratio, low <= ratio <= high, bool(limits.acceptance), width)


def run(parameters, array, length_m):
    kz, qh = velocity_pressure(parameters, parameters.exposure.adopted)
    zones = zone_pressures(parameters, qh, array.tilt)
    area, fixing, climate = array.total_area_m2, parameters.fixing, parameters.climate
    dead = array.module_weight_kg * GRAVITY / array.module_area_m2 / 1000 + fixing.accessory_load_kpa
    uplift = -zones["G"].envelope_kpa * area
    down = zones["G"].down_kpa * area
    theta = math.radians(array.tilt)
    moment, eccentricity, case = overturning(parameters, array, qh)
    friction = fixing.friction_coefficient * qh / 1000 / climate.service_divisor * area * fixing.friction_surfaces
    minimum = (parameters.limits.minimum_pressure_kpa * length_m * array.chord_m * math.sin(theta)
               / climate.service_divisor)
    return Study(kz, qh, zones, dead, dead * area, uplift, -zones["G"].suction0_kpa * area, down, friction,
                 max(uplift, down) * math.sin(theta), -zones["G"].envelope_kpa * array.chord_m,
                 zones["G"].down_kpa * array.chord_m, case, minimum, validity(parameters, array, length_m),
                 ground_altitude_factor(climate), eccentricity, moment, reactions(parameters, array, zones),
                 sensitivity(parameters, qh),
                 {k: velocity_pressure(parameters, k)[1] for k in parameters.exposure.categories},
                 capacity_check(parameters, array, zones))
