"""String voltages, currents, cable sizing and protections. Pure functions."""
import math
from dataclasses import dataclass


@dataclass(frozen=True)
class Module:
    pmax_w: float
    vmp_v: float
    imp_a: float
    isc_a: float
    series_fuse_a: float
    voc_cold_v: float
    vmp_cold_v: float
    vmp_hot_v: float


@dataclass(frozen=True)
class Inverter:
    vdc_max_v: float
    mppt_min_v: float
    mppt_max_v: float
    vfull_min_v: float
    mppt_current_a: float
    mppt_isc_a: float
    mppt_count: int
    strings_per_mppt: int


@dataclass(frozen=True)
class Site:
    module: Module
    inverter: Inverter
    string_plan: tuple
    pitch_m: float
    structure_length_m: float
    current_factor: float
    positions: tuple = ()  # (area, east, north) of every module when the user defines the areas
    row_bearing_deg: float = 0.0


@dataclass(frozen=True)
class Limits:
    max_by_voltage: int
    max_by_mppt: int
    min_full_load: int
    min_mppt: int

    @property
    def maximum(self):
        return min(self.max_by_voltage, self.max_by_mppt)


@dataclass(frozen=True)
class String:
    id: str
    inverter: int
    mppt: int
    modules: int
    first: int
    last: int
    length_m: float
    voc_cold_v: float
    vmp_hot_v: float
    vmp_cold_v: float
    vmp_stc_v: float
    kwp: float
    drops: dict


@dataclass(frozen=True)
class Channel:
    inverter: int
    mppt: int
    modules: int
    kwp: float
    imp_a: float
    isc_a: float


@dataclass(frozen=True)
class Study:
    limits: Limits
    strings: tuple
    channels: tuple
    section_mm2: float
    worst_drop: dict
    design_current_a: float
    ampacity_a: float
    loss_pct: float
    inverter_x_m: float
    reverse_current_a: float
    voltages_ok: bool
    currents_ok: bool
    drop_ok: bool
    ampacity_ok: bool
    fuses_needed: bool


def limits(module, inverter):
    return Limits(int(inverter.vdc_max_v // module.voc_cold_v), int(inverter.mppt_max_v // module.vmp_cold_v),
                  math.ceil(inverter.vfull_min_v / module.vmp_hot_v),
                  math.ceil(inverter.mppt_min_v / module.vmp_hot_v))


def run_length(site, inverter_x, position):
    """Distance from the inverters to a module, measured along and across the reference axis."""
    bearing = math.radians(site.row_bearing_deg)
    _, east, north = position
    d_east, d_north = east - inverter_x * math.sin(bearing), north - inverter_x * math.cos(bearing)
    along = d_east * math.sin(bearing) + d_north * math.cos(bearing)
    across = d_east * math.cos(bearing) - d_north * math.sin(bearing)
    return abs(along) + abs(across)


def string_ends(site, inverter_x, first, last):
    """Lengths of the two runs from a string to the inverters."""
    if site.positions:
        return [run_length(site, inverter_x, site.positions[n - 1]) for n in (first, last)]
    return [abs(inverter_x - (first - 1) * site.pitch_m), abs(inverter_x - last * site.pitch_m)]


def spanning(site, strings):
    """Strings whose modules stand in more than one area."""
    return tuple(s.id for s in strings
                 if len({p[0] for p in site.positions[s.first - 1:s.last]}) > 1)


def build_strings(site, cable, inverter_x):
    """Strings numbered along the row; circuit length runs from both ends of the string to the inverters."""
    module, strings, first = site.module, [], 1
    per_mppt = site.inverter.strings_per_mppt
    for inverter, lengths in enumerate(site.string_plan, start=1):
        for index, count in enumerate(lengths):
            last = first + count - 1
            length = sum(string_ends(site, inverter_x, first, last)) + cable.extra_length_m
            vmp = count * module.vmp_v
            drops = {s: (module.imp_a * cable.resistivity * length / s) / vmp * 100 for s in cable.sections_mm2}
            strings.append(String(f"S{len(strings) + 1}", inverter, index // per_mppt + 1, count, first, last, length,
                                  count * module.voc_cold_v, count * module.vmp_hot_v, count * module.vmp_cold_v,
                                  vmp, count * module.pmax_w / 1000, drops))
            first = last + 1
    return tuple(strings)


def channels(strings, module):
    grouped = {}
    for s in strings:
        grouped.setdefault((s.inverter, s.mppt), []).append(s)
    return tuple(Channel(inverter, mppt, sum(s.modules for s in items),
                         sum(s.modules for s in items) * module.pmax_w / 1000,
                         len(items) * module.imp_a, len(items) * module.isc_a)
                 for (inverter, mppt), items in grouped.items())


def choose_section(worst, cable):
    """Smallest section, not below the minimum, that meets the voltage drop; otherwise the largest."""
    usable = [s for s in cable.sections_mm2 if s >= cable.minimum_section_mm2]
    return next((s for s in usable if worst[s] <= cable.max_drop_pct), usable[-1])


def run(parameters, site):
    cable, module, inverter = parameters.cable, site.module, site.inverter
    inverter_x = parameters.position.ratio_of_length * site.structure_length_m
    bounds = limits(module, inverter)
    strings = build_strings(site, cable, inverter_x)
    paired = channels(strings, module)
    worst = {s: max(item.drops[s] for item in strings) for s in cable.sections_mm2}
    section = choose_section(worst, cable)
    design = module.isc_a * site.current_factor
    ampacity = cable.ampacity_30c_a * cable.temperature_factor
    power = sum(s.kwp for s in strings)
    loss = sum(s.drops[section] * s.kwp for s in strings) / power
    reverse = (inverter.strings_per_mppt - 1) * module.isc_a
    return Study(
        bounds, strings, paired, section, worst, design, ampacity, loss, inverter_x, reverse,
        all(bounds.min_full_load <= s.modules <= bounds.maximum for s in strings),
        all(c.imp_a <= inverter.mppt_current_a and c.isc_a <= inverter.mppt_isc_a for c in paired),
        worst[section] <= cable.max_drop_pct, ampacity >= design, reverse > module.series_fuse_a)
