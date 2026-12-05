"""Design parameters of the final sizing. See docs/design-parameters.md."""
from dataclasses import dataclass

from pvharness.core.errors import ParameterError
from pvharness.core.parameters import ParameterReader


@dataclass(frozen=True)
class Losses:
    soiling_pct: float
    mismatch_pct: float
    other_pct: float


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
class Use:
    windows_h: tuple
    usage_hours: tuple
    pr_offsets: tuple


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


def parse(raw):
    root = ParameterReader(raw, "sizing-production")
    losses, thermal = root.section("losses"), root.section("thermal")
    uncertainty, degradation, use = root.section("uncertainty"), root.section("degradation"), root.section("use")
    exceedance = tuple((str(name), float(z)) for name, z in root.raw("exceedance"))
    if "P90" not in dict(exceedance):
        raise ParameterError("sizing-production.exceedance: P90 is required")
    years = degradation.integer("years", 1, 60)
    report = tuple(int(v) for v in degradation.series("report_years"))
    if any(not 1 <= v <= years for v in report):
        raise ParameterError("sizing-production.degradation.report_years: outside the service life")
    return Parameters(
        Losses(losses.number("soiling_pct", 0, 50), losses.number("mismatch_pct", 0, 50),
               losses.number("other_pct", 0, 50)),
        Thermal(thermal.number("day_temperature_rise_k", 0, 30), thermal.number("operating_irradiance_factor", 0.5, 3)),
        {name: uncertainty.number(name, 0, 50)
         for name in ("irradiance_pct", "model_pct", "losses_pct", "variability_pct")},
        exceedance,
        Degradation(degradation.number("first_year_pct", 0, 20), degradation.number("annual_pct", 0, 10), years,
                    report),
        Use(use.series("windows_h"), use.series("usage_hours"), use.series("pr_offsets")),
        root.text("irradiance_database"), root.section("output_text").data)
