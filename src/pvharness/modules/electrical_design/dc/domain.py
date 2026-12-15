"""String voltages, currents, cable sizing and protections. Pure functions."""
import math
from dataclasses import dataclass, replace

from pvharness.core.errors import ParameterError
from pvharness.shared import adiabatic
from pvharness.shared import cable_ampacity as ampacity_tables

CONDUCTOR = "copper"  # PV cable is tinned copper, class 5 (EN 50618 / IEC 62930)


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
    mount_height_m: float = 0.0  # of the modules above the ground: the cable comes down from here to the inverter
    cable_tables: object = None  # stored ampacity tables (`shared.cable_ampacity.CableTables`), set by the module
    per_row: int = 0  # modules in one row of a layout of parallel rows; 0: one line along the structure
    row_pitch_m: float = 0.0  # distance between the rows, across them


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
    section_mm2: float = 0.0  # adopted for this string; the same for all unless each string is sized on its own


@dataclass(frozen=True)
class Channel:
    inverter: int
    mppt: int
    modules: int
    kwp: float
    imp_a: float
    isc_a: float


@dataclass(frozen=True)
class BypassStudy:
    groups: int
    boxes: int
    fuses: int
    extension_m: float
    loss_pct: float  # of the fuses and switch contacts, over the power of the field
    switch_ok: bool
    fuse_ok: bool
    outage_ok: bool  # a string with its largest group out stays in the MPPT window
    least_left: int  # modules left in the string that loses its largest group
    voltage_fall_pct: float  # largest fall of a string voltage with a group out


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
    ampacity_base_a: float = 0.0  # at the base ambient of the table or at 30 C when declared
    ampacity_factor: float = 1.0  # for the ambient under the modules
    drop_max_pct: float = 0.0  # largest drop of a string with its adopted section
    sections: tuple = ()  # adopted sections, smallest first
    bypass: object = None  # BypassStudy for strings wired in groups
    plan: tuple = ()  # string lengths per inverter, in the order along the structure
    cable_loss_pct: float = 0.0  # of the conductors alone; `loss_pct` adds the bypass boxes

    @property
    def per_string(self):
        return len(self.sections) > 1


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


def string_ends(site, inverter_x, first, last, leapfrog=False):
    """Lengths of the two runs from a string to the inverters. In a leapfrog string both ends stand at the inverter
    side, so the run is the one to the near end, twice."""
    if leapfrog:
        near = min(string_ends(site, inverter_x, first, last))
        return [near, near]
    if site.positions:
        return [run_length(site, inverter_x, site.positions[n - 1]) for n in (first, last)]
    if site.per_row:
        # modules numbered row after row; the inverters stand at the first row, the run goes along and then across
        def end(n, side):
            row, place = divmod(n - 1, site.per_row)
            return abs(inverter_x - (place + side) * site.pitch_m) + row * site.row_pitch_m
        return [end(first, 0), end(last, 1)]
    return [abs(inverter_x - (first - 1) * site.pitch_m), abs(inverter_x - last * site.pitch_m)]


def spanning(site, strings):
    """Strings whose modules stand in more than one area."""
    return tuple(s.id for s in strings
                 if len({p[0] for p in site.positions[s.first - 1:s.last]}) > 1)


def extra_length(site, cable, inverter_height_m):
    """Cable beyond the runs along the layout, for each string. The user's value when declared; otherwise the vertical
    run of the two conductors from the height of the modules down to the inverter, which the geometry gives."""
    if cable.extra_length_m is not None:
        return cable.extra_length_m
    return 2 * max(0.0, site.mount_height_m - inverter_height_m)


def hot_resistivity(cable):
    """Resistivity of the declared value at 20 °C, brought to the conductor temperature of the cable (CHG-114)."""
    return adiabatic.resistivity_at(cable.resistivity, cable.resistance_temperature_c, CONDUCTOR)


def groups(modules, per_group):
    """Groups of a string: all of `per_group` modules, the remainder joined to the far group."""
    return max(1, modules // per_group)


def bypass_study(cable, strings, module, design, bounds):
    box, field_w = cable.bypass, sum(s.kwp for s in strings) * 1000
    count = sum(groups(s.modules, box.modules_per_group) for s in strings)
    loss = (2 * count * box.fuse_loss_w + count * box.switch_loss_w) / field_w * 100
    largest = lambda s: box.modules_per_group + s.modules % box.modules_per_group if s.modules >= box.modules_per_group \
        else s.modules
    left = min(s.modules - largest(s) for s in strings)
    fall = max(largest(s) / s.modules for s in strings) * 100
    return BypassStudy(count, count, 2 * count, count * box.extension_m_per_group, loss,
                       box.switch_rating_a >= design, design <= box.fuse_rating_a <= module.series_fuse_a,
                       left >= bounds.min_mppt, left, fall)


def build_strings(site, cable, inverter_x, extra=0.0):
    """Strings numbered along the row; circuit length runs from both ends of the string to the inverters."""
    module, strings, first = site.module, [], 1
    per_mppt = site.inverter.strings_per_mppt
    rho = hot_resistivity(cable)
    for inverter, lengths in enumerate(site.string_plan, start=1):
        for index, count in enumerate(lengths):
            last = first + count - 1
            leapfrog = cable.leapfrog_extra_m is not None
            ends = string_ends(site, inverter_x, first, last, leapfrog)
            if cable.bypass is not None:  # trunk out to the far end through every box and return along the string
                length = 2 * max(ends) + extra + groups(count, cable.bypass.modules_per_group) \
                    * cable.bypass.extension_m_per_group
            else:
                length = sum(ends) + extra + (count * cable.leapfrog_extra_m if leapfrog else 0.0)
            vmp = count * module.vmp_v
            drops = {s: (module.imp_a * rho * length / s) / vmp * 100 for s in cable.sections_mm2}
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


def capacity(cable, tables, section):
    """(ampacity at its base, factor, ampacity) of a section: the declared pair, or read from the stored tables."""
    sun = cable.sun_factor if cable.sun_exposed else 1.0
    if cable.ampacity_30c_a is not None:
        return cable.ampacity_30c_a, cable.temperature_factor, cable.ampacity_30c_a * cable.temperature_factor * sun
    if tables is None:
        raise ParameterError("electrical-design.dc: the ampacity is not declared and no cable table was given")
    base = ampacity_tables.base_ampacity(tables, cable.installation, section)
    factor = ampacity_tables.temperature_factor(tables, cable.ambient_under_modules_c)
    return base, factor, base * factor * sun


def choose_section(worst, cable, ampacities, design):
    """Smallest section, not below the minimum, that carries the design current and meets the voltage drop;
    otherwise the largest that carries it (or the largest, when none does)."""
    usable = [s for s in cable.sections_mm2 if s >= cable.minimum_section_mm2]
    capable = [s for s in usable if ampacities[s] >= design]
    return next((s for s in capable if worst[s] <= cable.max_drop_pct), (capable or usable)[-1])


def joined(sections, and_word):
    """`4, 6 y 10` for the adopted sections, or the single one."""
    said = [f"{s:g}" for s in sections]
    return said[0] if len(said) == 1 else f"{', '.join(said[:-1])} {and_word} {said[-1]}"


def adopt(strings, worst, cable, ampacities, design):
    """The strings with their adopted section: one for all (the worst string decides) or each its own (CHG-252)."""
    if cable.sizing == "per_string":
        return tuple(replace(s, section_mm2=choose_section(s.drops, cable, ampacities, design)) for s in strings)
    section = choose_section(worst, cable, ampacities, design)
    return tuple(replace(s, section_mm2=section) for s in strings)


def arranged(site, inverter_x):
    """The plan with the longer strings of every inverter at the end of its modules farther from the inverters, where
    their higher voltage keeps the drop of the longer circuit down (CHG-252)."""
    found, first = [], 1
    for lengths in site.string_plan:
        last = first + sum(lengths) - 1
        near_start = (lambda e: e[0] < e[1])(string_ends(site, inverter_x, first, last))
        found.append(tuple(sorted(lengths, reverse=not near_start)))
        first = last + 1
    return tuple(found)


def run(parameters, site):
    cable, module, inverter = parameters.cable, site.module, site.inverter
    inverter_x = parameters.position.ratio_of_length * site.structure_length_m
    bounds = limits(module, inverter)
    site = replace(site, string_plan=arranged(site, inverter_x))
    strings = build_strings(site, cable, inverter_x, extra_length(site, cable, parameters.position.height_m))
    paired = channels(strings, module)
    worst = {s: max(item.drops[s] for item in strings) for s in cable.sections_mm2}
    rear = 1 + getattr(cable, "bifacial_gain_pct", 0.0) / 100  # bifacial modules carry more current than their STC Isc
    design = module.isc_a * rear * site.current_factor
    found = {s: capacity(cable, site.cable_tables, s) for s in cable.sections_mm2}
    strings = adopt(strings, worst, cable, {s: c[2] for s, c in found.items()}, design)
    used = tuple(sorted({s.section_mm2 for s in strings}))
    section, governing = used[-1], used[0]  # the largest is published; the smallest decides the ampacity check
    base, factor, ampacity = found[governing]
    power = sum(s.kwp for s in strings)
    loss = sum(s.drops[s.section_mm2] * s.kwp for s in strings) / power
    drop = max(s.drops[s.section_mm2] for s in strings)
    boxes = None if cable.bypass is None else bypass_study(cable, strings, module, design, bounds)
    cable_loss, loss = loss, loss + (boxes.loss_pct if boxes else 0.0)
    reverse = (inverter.strings_per_mppt - 1) * module.isc_a * rear
    return Study(
        bounds, strings, paired, section, worst, design, ampacity, loss, inverter_x, reverse,
        all(bounds.min_full_load <= s.modules <= bounds.maximum for s in strings),
        all(c.imp_a <= inverter.mppt_current_a and c.isc_a <= inverter.mppt_isc_a for c in paired),
        drop <= cable.max_drop_pct, ampacity >= design, reverse > module.series_fuse_a, base, factor, drop, used,
        bypass=boxes, cable_loss_pct=cable_loss, plan=site.string_plan)
