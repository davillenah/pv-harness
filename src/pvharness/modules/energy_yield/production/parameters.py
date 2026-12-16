"""Design parameters of the final sizing. See docs/design-parameters.md."""
from dataclasses import dataclass

from pvharness.core.errors import ParameterError
from pvharness.core.parameters import ParameterReader


CABLE_MODELS = ("rated", "hourly")


@dataclass(frozen=True)
class Losses:
    soiling_pct: float
    mismatch_pct: float
    other_pct: float
    lid_pct: object = None  # light-induced degradation, from the module datasheet
    quality_pct: object = None  # loss from the power tolerance of the module, from its datasheet
    unavailability_pct: object = None  # grid outages and maintenance, declared with its source
    auxiliary_pct: object = None  # own consumption of inverters and monitoring
    module_source: str = ""
    operation_source: str = ""
    letid_pct: object = None  # light and elevated temperature induced degradation, from the module datasheet
    snow_pct: object = None  # yearly snow loss of the site, from a snow study or a model, with its source
    spectral_pct: object = None  # spectral mismatch of the site and technology, with its source
    site_source: str = ""

    @property
    def module_declared(self):
        return self.lid_pct is not None and self.quality_pct is not None

    @property
    def operation_declared(self):
        return self.unavailability_pct is not None and self.auxiliary_pct is not None


@dataclass(frozen=True)
class Bifacial:
    """Rear face of a bifacial module: its bifaciality and the declared rear losses."""
    bifaciality_pct: float
    rear_shading_pct: float
    rear_mismatch_pct: float
    source: str


@dataclass(frozen=True)
class Thermal:
    day_temperature_rise_k: float
    operating_irradiance_factor: float


@dataclass(frozen=True)
class Degradation:
    first_year_pct: float
    annual_pct: float
    years: int
    report_years: tuple


@dataclass(frozen=True)
class Demand:
    """Yearly use of the main load: running hours and the range of its consumption while running."""
    hours_per_year: float
    consumption_low_kw: float
    consumption_high_kw: float


@dataclass(frozen=True)
class Use:
    windows_h: tuple
    usage_hours: tuple
    pr_offsets: tuple
    demand: object = None
    monthly_demand_kwh: tuple = ()  # twelve monthly consumptions of the site; empty: no monthly coverage
    daily_profile_kw: tuple = ()  # 24 hourly mean powers of the load, solar time; empty: no hourly balance
    demand_source: str = ""


@dataclass(frozen=True)
class LowLight:
    """Relative efficiency of the module at low irradiance (IEC 61853-1 or datasheet): (W/m², % of the STC one)."""
    points: tuple
    source: str


@dataclass(frozen=True)
class InverterCurve:
    """Efficiency of the inverter at part load (datasheet, EN 50530 or CEC points): (% of the AC rating, %)."""
    points: tuple
    source: str


@dataclass(frozen=True)
class Emissions:
    """Emission factor of the grid the energy displaces, from an official source of a given year."""
    factor_kg_kwh: float
    source: str
    year: int


@dataclass(frozen=True)
class Parameters:
    losses: Losses
    thermal: Thermal
    uncertainty_pct: dict
    exceedance: tuple
    degradation: Degradation
    use: Use
    irradiance_database: str
    text: dict
    variability_source: str = ""  # where the yearly irradiance variability comes from
    emissions: object = None  # Emissions; None: the avoided CO2 stays open
    low_light: object = None  # LowLight; None: the low irradiance loss stays open
    module_faces: str = ""  # "monofacial" closes the bifacial gain; "bifacial" or empty keeps it open
    module_faces_source: str = ""
    inverter_curve: object = None  # InverterCurve; None: one catalogue efficiency at every load
    bifacial: object = None  # Bifacial; only with module_faces bifacial
    cable_losses: str = "rated"  # "hourly": the cable loss follows the square of the power hour by hour (CHG-262)


def _demand(use):
    if use.raw("demand", None) is None:
        return None
    reader = use.section("demand")
    low = reader.number("consumption_low_kw", 0.001)
    return Demand(reader.number("hours_per_year", 1, 8784), low, reader.number("consumption_high_kw", low))


def _load_curves(use):
    """Optional monthly demand (12 values, kWh) and daily load profile (24 values, kW), with their source."""
    found = []
    for key, count in (("monthly_demand_kwh", 12), ("daily_profile_kw", 24)):
        if use.raw(key, None) is None:
            found.append(())
            continue
        values = tuple(float(v) for v in use.series(key, count))
        if min(values) < 0:
            raise ParameterError(f"energy-yield.production.use.{key}: no negative values")
        found.append(values)
    source = use.text("demand_source", "")
    if any(found) and not source.strip():
        raise ParameterError("energy-yield.production.use: give the demand_source of the declared demand")
    return (*found, source)


def _faces(root):
    faces = root.text("module_faces", "")
    if faces not in ("", "monofacial", "bifacial"):
        raise ParameterError("energy-yield.production.module_faces: monofacial or bifacial")
    source = root.text("module_faces_source", "")
    if faces and not source.strip():
        raise ParameterError("energy-yield.production.module_faces: give its module_faces_source")
    return faces, source


def _bifacial(root, faces):
    present = root.raw("bifacial", None) is not None
    if faces != "bifacial":
        if present:
            raise ParameterError("energy-yield.production.bifacial: only for module_faces bifacial")
        return None
    if not present:
        return None  # the gain stays open until the rear face is declared
    reader = root.section("bifacial")
    return Bifacial(reader.number("bifaciality_pct", 1, 100), reader.number("rear_shading_pct", 0, 50),
                    reader.number("rear_mismatch_pct", 0, 20), _source(reader, "bifacial"))


def _source(reader, section):
    text = reader.text("source", "")
    if not text.strip():
        raise ParameterError(f"energy-yield.production.{section}.source: give the source of the declared values")
    return text


def _low_light(root):
    if root.raw("low_light", None) is None:
        return None
    reader = root.section("low_light")
    points = reader.raw("points")
    try:
        found = tuple((float(g), float(eta)) for g, eta in points)
    except (TypeError, ValueError) as error:
        raise ParameterError("energy-yield.production.low_light.points: a list of [irradiance W/m², efficiency %]") from error
    if not found or len(found) > 4 or any(not 50 <= g < 1000 or not 50 <= eta <= 110 for g, eta in found):
        raise ParameterError("energy-yield.production.low_light.points: one to four points below 1000 W/m², with the "
                             "relative efficiency in % of the STC one")
    return LowLight(found, _source(reader, "low_light"))


def _inverter_curve(root):
    if root.raw("inverter_curve", None) is None:
        return None
    reader = root.section("inverter_curve")
    where = "energy-yield.production.inverter_curve.points"
    try:
        found = tuple((float(load), float(eta)) for load, eta in reader.raw("points"))
    except (TypeError, ValueError) as error:
        raise ParameterError(f"{where}: a list of [load % of the AC rating, efficiency %]") from error
    loads = [load for load, _ in found]
    if not 2 <= len(found) <= 12 or loads != sorted(set(loads)) or any(
            not 1 <= load <= 120 or not 50 <= eta <= 100 for load, eta in found):
        raise ParameterError(f"{where}: two to twelve points with rising load from 1 to 120 % and efficiency from "
                             "50 to 100 %")
    return InverterCurve(found, _source(reader, "inverter_curve"))


def _emissions(root):
    if root.raw("emissions", None) is None:
        return None
    reader = root.section("emissions")
    return Emissions(reader.number("grid_factor_kg_kwh", 0.001, 2), reader.text("source"),
                     reader.integer("year", 1990, 2100))


def _losses(losses):
    """The losses of the chain; the module and operation ones only when declared, each pair with its source."""
    optional = {key: None if losses.raw(key, None) is None else losses.number(key, 0, 20)
                for key in ("lid_pct", "quality_pct", "unavailability_pct", "auxiliary_pct")}
    for pair, source in ((("lid_pct", "quality_pct"), "module_source"),
                         (("unavailability_pct", "auxiliary_pct"), "operation_source")):
        given = [optional[key] is not None for key in pair]
        if any(given) and not all(given):
            raise ParameterError(f"energy-yield.production.losses: {pair[0]} and {pair[1]} are declared together")
        if all(given) and not losses.raw(source, ""):
            raise ParameterError(f"energy-yield.production.losses.{source}: required with {pair[0]}")
    extra = {key: None if losses.raw(key, None) is None else losses.number(key, -5, 30)
             for key in ("letid_pct", "snow_pct", "spectral_pct")}
    if extra["letid_pct"] is not None and not losses.raw("module_source", ""):
        raise ParameterError("energy-yield.production.losses.module_source: required with letid_pct")
    if (extra["snow_pct"] is not None or extra["spectral_pct"] is not None) and not losses.raw("site_source", ""):
        raise ParameterError("energy-yield.production.losses.site_source: required with snow_pct or spectral_pct")
    if extra["letid_pct"] is not None and extra["letid_pct"] < 0 or extra["snow_pct"] is not None and extra["snow_pct"] < 0:
        raise ParameterError("energy-yield.production.losses: letid_pct and snow_pct are losses, never negative")
    return Losses(losses.number("soiling_pct", 0, 50), losses.number("mismatch_pct", 0, 50),
                  losses.number("other_pct", 0, 50), **optional, module_source=losses.raw("module_source", ""),
                  operation_source=losses.raw("operation_source", ""), **extra,
                  site_source=losses.raw("site_source", ""))


def parse(raw):
    root = ParameterReader(raw, "energy-yield.production")
    losses, thermal = root.section("losses"), root.section("thermal")
    uncertainty, degradation, use = root.section("uncertainty"), root.section("degradation"), root.section("use")
    try:
        exceedance = tuple((str(name), float(z)) for name, z in root.raw("exceedance"))
    except (TypeError, ValueError) as error:
        raise ParameterError("energy-yield.production.exceedance: a list of [name, z] pairs") from error
    if "P90" not in dict(exceedance):
        raise ParameterError("energy-yield.production.exceedance: P90 is required")
    years = degradation.integer("years", 1, 60)
    report = tuple(int(v) for v in degradation.series("report_years"))
    if any(not 1 <= v <= years for v in report):
        raise ParameterError("energy-yield.production.degradation.report_years: outside the service life")
    return Parameters(
        _losses(losses),
        Thermal(thermal.number("day_temperature_rise_k", 0, 30), thermal.number("operating_irradiance_factor", 0.5, 3, default=1.0)),
        {name: uncertainty.number(name, 0, 50)
         for name in ("irradiance_pct", "model_pct", "losses_pct", "variability_pct")},
        exceedance,
        Degradation(degradation.number("first_year_pct", 0, 20), degradation.number("annual_pct", 0, 10), years,
                    report),
        Use(use.series("windows_h"), use.series("usage_hours"), use.series("pr_offsets"), _demand(use), *_load_curves(use)),
        root.text("irradiance_database"), root.section("output_text").data,
        uncertainty.text("variability_source", ""), _emissions(root), _low_light(root), *_faces(root),
        _inverter_curve(root), _bifacial(root, _faces(root)[0]), _cable_losses(root))


def _cable_losses(root):
    """How the cable loss of the electrical design, given at rated power, enters the yearly chain."""
    model = str(root.raw("cable_losses", "rated"))
    if model not in CABLE_MODELS:
        raise ParameterError(f"energy-yield.production.cable_losses: one of {', '.join(CABLE_MODELS)}")
    return model
