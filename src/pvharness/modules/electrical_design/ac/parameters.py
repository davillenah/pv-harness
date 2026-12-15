"""Design parameters of the AC design. See docs/design-parameters.md."""
from dataclasses import dataclass

from pvharness.core.errors import ParameterError
from pvharness.core.parameters import ParameterReader
from pvharness.modules.electrical_design.ac import coordination
from pvharness.shared import adiabatic
from pvharness.shared.cable_ampacity import ARRANGEMENTS, FEEDER_METHODS, INSULATIONS


@dataclass(frozen=True)
class Cable:
    section_mm2: float
    resistance_ohm_km: float
    ampacity_a: object  # declared, or None: it is then read from the stored tables for the feeder's way of running


@dataclass(frozen=True)
class Install:
    """How the feeder runs: what the stored ampacity tables need."""
    insulation: str
    method: str
    ambient_c: float
    circuits: int
    arrangement: str = "bunched"  # column of the grouping table: bunched, single_layer_surface, perforated_tray, ladder


@dataclass(frozen=True)
class Feeder:
    length_m: float
    conductor: str
    resistance_temperature_c: float
    max_drop_pct: float
    cables: tuple
    install: object = None  # Install; needed when a cable does not declare its ampacity
    max_drop_source: str = ""  # where the limit comes from: a standard or the declared design criterion
    sun_exposed: bool = False  # the feeder runs in direct sunlight: an additional ampacity factor (AEA 90364-7-771)
    sun_factor: float = 1.0  # that factor, set by the module from the stored standard when the feeder is exposed


@dataclass(frozen=True)
class Protection:
    breaker_ratings_a: tuple
    breaker_margin: float
    curve: str
    short_circuit_ka: float
    inverter_fault_factor: float
    conventional_current_factor: float  # I2 / In of the breaker, from its product standard
    overload_limit_factor: float  # I2 / Iz that the wiring regulation allows
    overload_source: str


@dataclass(frozen=True)
class Metering:
    ct_primaries_a: tuple
    ct_secondary_a: float
    ct_margin: float
    export_control: bool = True  # False: no export control, so no meter nor current transformers are sized


@dataclass(frozen=True)
class Transformer:
    rated_kva: float
    impedance_pct: float


@dataclass(frozen=True)
class SupplyCable:
    """From the transformers to the connection point."""
    length_m: float
    resistance_ohm_km: float
    reactance_ohm_km: float


@dataclass(frozen=True)
class Fault:
    """Data of the short-circuit check of the feeders: catalogue values of the breakers and the conductor."""
    breaking_capacity_ka: float  # Icu of the breakers of the inverters and of generation
    clearing_time_s: float  # longest time the breaker takes to clear the fault, from its curve
    material: str
    insulation: str
    let_through_a2s: object = None  # I²t let through by a current-limiting breaker, from its curve; None: Ik² t
    available_ka: object = None  # fault current at the connection point given by the utility
    available_source: str = ""


@dataclass(frozen=True)
class Parameters:
    feeder: Feeder
    protection: Protection
    metering: Metering
    nominal_voltage_v: float
    text: dict
    supply_transformers: tuple = ()  # transformers feeding the connection point, when known
    supply_cable: object = None  # SupplyCable; None: the bound is taken at the transformer terminals
    fault_voltage_factor: object = None  # of the standard in use; without it the estimate is no bound
    impedance_tolerance_pct: object = None
    fault: object = None  # Fault; None: the short-circuit check stays open
    selectivity: object = None  # coordination.Selectivity; None: selectivity stays open
    raceways: tuple = ()  # coordination.Raceway; empty: raceway fill stays open
    communications: object = None  # coordination.Communications; None: the architecture stays open
    tables: object = None  # stored feeder tables (`shared.cable_ampacity.FeederTables`), set by the module
    board: object = None  # name of another project's board holding the inverter breakers; None: own generation board


def _board(root):
    """`board.external: true` (CHG-247): there is no generation board of this project; each inverter feeds its own
    breaker inside another project's board, named by `board.name`, and the scope ends at the outlet of those breakers."""
    if root.raw("board", None) is None:
        return None
    board = root.section("board")
    external = board.raw("external", False)
    if not isinstance(external, bool):
        raise ParameterError("electrical-design.ac.board.external: true or false")
    return board.text("name") if external else None


def _cable(reader):
    return Cable(reader.number("section_mm2", 1), reader.number("resistance_ohm_km", 0.01),
                 None if reader.raw("ampacity_a", None) is None else reader.number("ampacity_a", 1))


def _install(feeder, cables):
    """How the feeder runs, required only when a cable has no declared ampacity: a site fact, never guessed."""
    if all(c.ampacity_a is not None for c in cables):
        return None
    missing = [key for key in ("insulation", "method", "ambient_c") if feeder.raw(key, None) is None]
    if missing:
        raise ParameterError(f"electrical-design.ac.feeder.{missing[0]}: required to derive the ampacity of a cable that does "
                             f"not declare it")
    insulation, method = feeder.text("insulation"), feeder.text("method")
    for value, allowed, key in ((insulation, INSULATIONS, "insulation"), (method, FEEDER_METHODS, "method")):
        if value not in allowed:
            raise ParameterError(f"electrical-design.ac.feeder.{key}: {value!r} is not one of {', '.join(allowed)}")
    arrangement = feeder.raw("arrangement", "bunched")
    if arrangement not in ARRANGEMENTS:
        raise ParameterError(f"electrical-design.ac.feeder.arrangement: {arrangement!r} is not one of {', '.join(ARRANGEMENTS)}")
    return Install(insulation, method, feeder.number("ambient_c", -10, 80), feeder.integer("circuits", 1, 20, 1),
                   arrangement)


def _sun(feeder):
    value = feeder.raw("sun_exposed", False)
    if not isinstance(value, bool):
        raise ParameterError("electrical-design.ac.feeder.sun_exposed: true or false")
    return value


def _transformers(root):
    if root.raw("supply_transformers", None) is None:
        return ()
    return tuple(Transformer(item.number("rated_kva", 1), item.number("impedance_pct", 1, 25))
                 for item in root.items("supply_transformers"))


def _supply_cable(root):
    if root.raw("supply_cable", None) is None:
        return None
    reader = root.section("supply_cable")
    return SupplyCable(reader.number("length_m", 0), reader.number("resistance_ohm_km", 0),
                       reader.number("reactance_ohm_km", 0))


def _fault(root):
    if root.raw("fault", None) is None:
        return None
    reader = root.section("fault")
    material, insulation = reader.text("conductor_material"), reader.text("insulation")
    for value, allowed, key in ((material, adiabatic.materials(), "conductor_material"),
                                (insulation, adiabatic.insulations(), "insulation")):
        if value not in allowed:
            raise ParameterError(f"electrical-design.ac.fault.{key}: {value!r} is not one of {', '.join(allowed)}")
    available = _optional(reader, "available_ka", 0.1, 500)
    if available is not None and not reader.raw("available_source", ""):
        raise ParameterError("electrical-design.ac.fault.available_source: required with available_ka")
    return Fault(reader.number("breaking_capacity_ka", 0.1, 500),
                 reader.number("clearing_time_s", 0.001, adiabatic.MAX_DURATION_S), material, insulation,
                 _optional(reader, "let_through_a2s", 1, 1e12), available, reader.raw("available_source", ""))


def _optional(root, key, low, high):
    return None if root.raw(key, None) is None else root.number(key, low, high)


def _export_control(metering):
    value = metering.data.get("export_control", True)
    if not isinstance(value, bool):
        raise ParameterError("electrical-design.ac.metering.export_control: true or false")
    return value


def parse(raw):
    root = ParameterReader(raw, "electrical-design.ac")
    feeder, protection, metering = root.section("feeder"), root.section("protection"), root.section("metering")
    cables = tuple(sorted((_cable(item) for item in feeder.items("cables")), key=lambda c: c.section_mm2))
    return Parameters(
        Feeder(feeder.number("length_m", 0.1), feeder.text("conductor"), feeder.number("resistance_temperature_c", 0),
               feeder.number("max_drop_pct", 0.1, 10), cables, _install(feeder, cables),
               feeder.text("max_drop_source"), _sun(feeder)),
        Protection(tuple(sorted(protection.series("breaker_ratings_a"))), protection.number("breaker_margin", 1, 2),
                   protection.text("curve"),
                   protection.number("short_circuit_ka", 0.1), protection.number("inverter_fault_factor", 1, 5),
                   protection.number("conventional_current_factor", 1, 2), protection.number("overload_limit_factor", 1, 2),
                   protection.text("overload_source")),
        Metering(tuple(sorted(metering.series("ct_primaries_a"))), metering.number("ct_secondary_a", 1),
                 metering.number("ct_margin", 1, 3), _export_control(metering)),
        root.number("nominal_voltage_v", 100),
        root.section("output_text").data, _transformers(root), _supply_cable(root),
        _optional(root, "fault_voltage_factor", 1, 1.2), _optional(root, "transformer_impedance_tolerance_pct", 0, 20),
        _fault(root), coordination.parse_selectivity(root), coordination.parse_raceways(root),
        coordination.parse_communications(root), board=_board(root))
