"""Design parameters of the DC design. See docs/design-parameters.md."""
from dataclasses import dataclass

from pvharness.core.errors import ParameterError
from pvharness.core.parameters import ParameterReader
from pvharness.shared import inverter_position
from pvharness.shared.cable_ampacity import CONDUCTOR_C, INSTALLATIONS


@dataclass(frozen=True)
class Bypass:
    """Strings split into groups, each with its own bypass box (CHG-247). The positive runs the row as a trunk through
    every box and the negative returns along the whole string; every box holds a changeover switch I-0-II and two gPV
    fuse holders. Ratings and losses are catalogue values with their source."""
    modules_per_group: int
    extension_m_per_group: float
    switch_rating_a: float
    fuse_rating_a: float
    fuse_loss_w: float  # each fuse at the module current
    switch_loss_w: float  # contacts of each switch at the module current
    source: str


@dataclass(frozen=True)
class Cable:
    extra_length_m: object  # metres the user declares for each string, or None: the design derives it from the heights
    max_drop_pct: float
    resistivity: float
    conductor_temperature_c: float
    ambient_under_modules_c: float
    sections_mm2: tuple
    minimum_section_mm2: float
    ampacity_30c_a: object  # declared with the factor, or None: the ampacity is then read from the stored tables
    temperature_factor: object
    bonding_section_mm2: float
    installation: str = "free_air"
    leapfrog_extra_m: object = None  # metres of cable per module of a leapfrog string; None: series wiring
    max_drop_source: str = ""  # where the limit comes from: a standard or the declared design criterion
    ampacity_source: str = ""  # origin of a declared ampacity and its factor (catalogue, standard); empty when read from tables
    bifacial_gain_pct: float = 0.0  # rear-side increase of the module short-circuit current (IEC 62548-1); 0: monofacial
    bifacial_gain_source: str = ""
    sun_exposed: bool = False  # runs in direct sunlight: an additional ampacity factor (AEA 90364-7-771)
    sun_factor: float = 1.0  # that factor, set by the module from the stored standard when the cable is exposed
    sizing: str = "uniform"  # one section for every string, or `per_string`: each string its own (CHG-252)
    bypass: object = None  # Bypass when the strings are wired in groups with bypass boxes
    drop_temperature_c: object = None  # of the conductor in service, for the voltage drop; None: conductor_temperature_c

    @property
    def resistance_temperature_c(self):
        return self.conductor_temperature_c if self.drop_temperature_c is None else self.drop_temperature_c


@dataclass(frozen=True)
class Parameters:
    cable: Cable
    text: dict
    position: object = None  # legacy own value; the layout (`layout.inverter_position`) owns it


def _ampacity(cable):
    """The declared pair (ampacity at 30 C and its factor), or two Nones: both or none, never half."""
    given = [cable.raw(key, None) is not None for key in ("ampacity_30c_a", "temperature_factor")]
    if any(given) and not all(given):
        raise ParameterError("electrical-design.dc.cable: give ampacity_30c_a and temperature_factor together, or neither")
    if not any(given):
        if cable.number("conductor_temperature_c", 0, 120) != CONDUCTOR_C:
            raise ParameterError(f"electrical-design.dc.cable.conductor_temperature_c: the stored ampacity is for a "
                                 f"{CONDUCTOR_C} C cable; declare ampacity_30c_a and temperature_factor for another")
        return None, None
    return cable.number("ampacity_30c_a", 1), cable.number("temperature_factor", 0.1, 1)


def _ampacity_source(cable):
    """The origin of a declared ampacity is required: a number without its source is not accepted."""
    return cable.text("ampacity_source") if cable.raw("ampacity_30c_a", None) is not None else ""


def _installation(cable):
    value = cable.text("installation", "free_air")
    if value not in INSTALLATIONS:
        raise ParameterError(f"electrical-design.dc.cable.installation: {value!r} is not one of {', '.join(INSTALLATIONS)}")
    return value


def _declared(cable):
    """The extra length of cable the user declares; empty means the design derives it, it is never asked."""
    return None if cable.raw("extra_length_m", None) is None else cable.number("extra_length_m", 0)


RHO20_RANGE = (0.016, 0.019)  # copper at 20 °C, plain or tinned (IEC 60228 class 5)


def _rho20(cable):
    """Resistivity of the copper at 20 °C; the drop brings it to the conductor temperature (CHG-114)."""
    low, high = RHO20_RANGE
    value = cable.number("resistivity_ohm_mm2_m", 0.01, 0.05)
    if not low <= value <= high:
        raise ParameterError(f"electrical-design.dc.cable.resistivity_ohm_mm2_m: give the copper resistivity at 20 °C "
                             f"({low} to {high} ohm mm2/m); the report brings it to the conductor temperature")
    return value


def _leapfrog(cable):
    """`wiring` is `series` (each module to its neighbour, the return runs the whole string back) or `leapfrog` (every
    other module on the way out and the rest on the way back, both ends at the inverter); the second needs the cable
    each jump adds per module."""
    wiring = cable.text("wiring", "series")
    if wiring not in WIRINGS:
        raise ParameterError(f"electrical-design.dc.cable.wiring: {wiring!r} is not one of {', '.join(WIRINGS)}")
    if wiring != "leapfrog":
        return None
    return cable.number("leapfrog_extra_m_per_module", 0.01, 10)


WIRINGS = ("series", "leapfrog", "bypass_groups")


def _bypass(cable):
    if cable.text("wiring", "series") != "bypass_groups":
        return None
    box = cable.section("bypass")
    return Bypass(box.integer("modules_per_group", 1, 20), box.number("extension_m_per_group", 0, 50),
                  box.number("switch_rating_a", 1, 1000), box.number("fuse_rating_a", 1, 1000),
                  box.number("fuse_loss_w", 0, 50), box.number("switch_loss_w", 0, 50), box.text("source"))


def _sun(cable):
    value = cable.raw("sun_exposed", False)
    if not isinstance(value, bool):
        raise ParameterError("electrical-design.dc.cable.sun_exposed: true or false")
    return value


def _bifacial(cable):
    """Rear-side gain of the short-circuit current of a bifacial module, with where it comes from."""
    if cable.raw("bifacial_current_gain_pct", None) is None:
        return 0.0, ""
    gain = cable.number("bifacial_current_gain_pct", 0, 50)
    if gain and not cable.raw("bifacial_current_gain_source", ""):
        raise ParameterError("electrical-design.dc.cable.bifacial_current_gain_source: required with "
                             "bifacial_current_gain_pct")
    return gain, cable.raw("bifacial_current_gain_source", "")


SIZINGS = ("uniform", "per_string")


def _sizing(cable):
    value = cable.text("sizing", "uniform")
    if value not in SIZINGS:
        raise ParameterError(f"electrical-design.dc.cable.sizing: {value!r} is not one of {', '.join(SIZINGS)}")
    return value


def parse(raw):
    root = ParameterReader(raw, "electrical-design.dc")
    cable = root.section("cable")
    sections = tuple(sorted(cable.series("sections_mm2")))
    minimum = cable.number("minimum_section_mm2", 1)
    if minimum not in sections:
        raise ParameterError("electrical-design.dc.cable.minimum_section_mm2: must be one of sections_mm2")
    return Parameters(
        Cable(_declared(cable), cable.number("max_drop_pct", 0.1, 10),
              _rho20(cable), cable.number("conductor_temperature_c", 0, 120),
              cable.number("ambient_under_modules_c", 0, 100), sections, minimum,
              *_ampacity(cable), cable.number("bonding_section_mm2", 1), _installation(cable), _leapfrog(cable),
              cable.text("max_drop_source"), _ampacity_source(cable), *_bifacial(cable), _sun(cable),
              sizing=_sizing(cable), bypass=_bypass(cable),
              drop_temperature_c=None if cable.raw("drop_temperature_c", None) is None
              else cable.number("drop_temperature_c", 0, 120)),
        root.section("output_text").data,
        inverter_position.parse(root.raw("inverter_position", None), "electrical-design.dc.inverter_position"))
