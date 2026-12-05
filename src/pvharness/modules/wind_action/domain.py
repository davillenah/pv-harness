"""Wind pressures, resultants and module verification for a free monoslope surface. Pure functions."""
import math
from dataclasses import dataclass

from pvharness.core.errors import SelectionError
from pvharness.modules.wind_action.parameters import ZONES

GRAVITY = 9.81
LOCAL_ZONES = ZONES[1:]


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
        return None if self.rear_kpa is None else max(self.suction_by_zone[z] for z in "BC") <= self.rear_kpa

    @property
    def front_ok(self):
        return None if self.front_kpa is None else self.down_max_kpa <= self.front_kpa

    @property
    def all_ok(self):
        return bool(self.interior_ok and self.edge_ok and self.front_ok)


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
    pressure_center_m: float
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


def coefficients_at(table, tilt):
    angles = list(table)
    if not angles[0] <= tilt <= angles[-1]:
        raise SelectionError(f"tilt {tilt} deg is outside the coefficient table")
    high = next(a for a in angles if a >= tilt)
    low = next(a for a in reversed(angles) if a <= tilt)
    share = 0 if high == low else (tilt - low) / (high - low)
    return {z: tuple(a + (b - a) * share for a, b in zip(table[low][z], table[high][z])) for z in ZONES}


def velocity_pressure(parameters, category):
    c = parameters.climate
    height = parameters.structure_height_m + parameters.module_rise_m
    kz = exposure_coefficient(parameters.exposure, category, height)
    return kz, c.air_factor * kz * c.topography * c.directionality * c.speed_m_s ** 2 * c.importance


def zone_pressures(parameters, qh, tilt):
    factor = qh * parameters.climate.gust / 1000
    return {z: Zone(mx, mn0, mn1, factor * mx, factor * mn0, factor * mn1)
            for z, (mx, mn0, mn1) in coefficients_at(parameters.coefficients, tilt).items()}


def capacity_check(parameters, array, zones):
    def design(load):
        return None if load is None else load / parameters.fixing.safety_factor / 1000

    return Capacity(design(array.rear_test_load_pa), design(array.front_test_load_pa),
                    {z: -zones[z].envelope_kpa for z in ZONES},
                    max(zones[z].down_kpa for z in LOCAL_ZONES))


def reactions(parameters, array, zones):
    """Service reaction per rail and support for several support spacings."""
    tributary = array.chord_m / parameters.fixing.rails_per_row
    rows = []
    for modules in parameters.fixing.support_spans_modules:
        span = modules * array.pitch_m
        area = tributary * span * parameters.fixing.continuity_factor
        rows.append(dict(s=span, interior_up=-zones["A"].suction0_kpa * area,
                         borde_up=-zones["C"].suction1_kpa * area, interior_dw=zones["A"].down_kpa * area,
                         borde_dw=zones["B"].down_kpa * area))
    return tuple(rows)


def sensitivity(parameters, qh):
    rows = []
    for tilt in parameters.coefficients:
        zones = zone_pressures(parameters, qh, tilt)
        rows.append(dict(theta=tilt, glob_up=-zones["G"].envelope_kpa, glob_dw=zones["G"].down_kpa,
                         loc_up=-min(zones[z].envelope_kpa for z in LOCAL_ZONES),
                         loc_dw=max(zones[z].down_kpa for z in LOCAL_ZONES)))
    return tuple(rows)


def run(parameters, array):
    kz, qh = velocity_pressure(parameters, parameters.exposure.adopted)
    zones = zone_pressures(parameters, qh, array.tilt)
    area, fixing = array.total_area_m2, parameters.fixing
    dead = array.module_weight_kg * GRAVITY / array.module_area_m2 / 1000 + fixing.accessory_load_kpa
    uplift = -zones["G"].suction1_kpa * area
    down = zones["G"].down_kpa * area
    theta = math.radians(array.tilt)
    center = fixing.pressure_center_fraction * array.chord_m
    eccentricity = array.projected_width_m / 2 - center * math.cos(theta)
    line_up = -zones["G"].suction1_kpa * array.chord_m
    return Study(kz, qh, zones, dead, dead * area, uplift, -zones["G"].suction0_kpa * area, down,
                 fixing.friction_coefficient * qh / 1000 * area,
                 max(-zones["G"].envelope_kpa * area, down) * math.sin(theta),
                 line_up, zones["G"].down_kpa * array.chord_m, center, eccentricity, line_up * eccentricity,
                 reactions(parameters, array, zones), sensitivity(parameters, qh),
                 {k: velocity_pressure(parameters, k)[1] for k in parameters.exposure.categories},
                 capacity_check(parameters, array, zones))
