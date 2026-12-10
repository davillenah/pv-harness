"""Application service: assembles the complete study from the domain model."""
from dataclasses import dataclass, replace

from pvharness.modules.solar_resource import optimum as optimum_search
from pvharness.modules.solar_resource.domain import MONTHS, SiteModel
from pvharness.modules.solar_resource.parameters import Plane
from pvharness.shared.climate import classify


@dataclass(frozen=True)
class Annual:
    ghi_daily: float
    poa_daily: float
    worst: int
    peak: int
    poa_mean: float
    ghi_mean: float
    beam_factor: float
    beam_factor_calendar: float

    @property
    def transposition_factor(self):
        return self.poa_daily / self.ghi_daily


@dataclass(frozen=True)
class Study:
    months: list
    annual: Annual
    optimum: object
    utilization_pct: float
    tilt_sensitivity: dict
    azimuth_sensitivity: dict
    albedo_sensitivity: dict
    nasa: list
    annex: list
    ghi_nasa: float
    ghi_annex: float
    poa_nasa: float
    poa_annex: float
    poa_pvgis: float
    north: list
    reference_ratios: list
    model_r_north: float
    model_r_reference: float
    climate: object = None  # Koppen-Geiger type, or None without the monthly precipitation


def _annual(model, months, ghi):
    totals = [m.plane.total for m in months]
    beam_weight = sum(d * m.beam_horizontal for d, m in zip(model.days, months))
    return Annual(
        ghi_daily=model.weighted(ghi), poa_daily=model.weighted(totals),
        worst=totals.index(min(totals)), peak=totals.index(max(totals)),
        poa_mean=sum(totals) / MONTHS, ghi_mean=sum(ghi) / MONTHS,
        beam_factor=sum(d * m.beam_horizontal * m.beam_factor for d, m in zip(model.days, months)) / beam_weight,
        beam_factor_calendar=model.weighted([m.beam_factor for m in months]))


def run(parameters):
    p, method = parameters, parameters.method
    model = SiteModel(p.latitude, p.solar_constant_kw, method.mean_day_numbers, method.days_per_month,
                      method.min_cos_zenith)
    points = method.integration_points
    months = model.monthly(p.ghi, p.plane, points)
    annual = _annual(model, months, p.ghi)
    best = optimum_search.search(model, p.ghi, p.plane.albedo, method.optimum_search, method.grid_points,
                                 method.sweep_points)

    def sweep(keys, field):
        return {str(k): model.annual(p.ghi, replace(p.plane, **{field: k}), method.sweep_points) for k in keys}

    nasa = model.monthly(p.ghi_nasa, p.plane, points)
    annex = model.monthly(p.ghi_annex, p.plane, points)
    north = model.monthly(p.ghi, replace(p.plane, azimuth=float(p.equator_azimuth)), points)
    reference = Plane(float(p.reference["tilt"]), float(p.reference["azimuth"]), p.plane.albedo)
    return Study(
        months=months, annual=annual, optimum=best, utilization_pct=annual.poa_daily / best.value * 100,
        tilt_sensitivity=sweep(p.tilt_sweep, "tilt"),
        azimuth_sensitivity=sweep(p.azimuth_sweep, "azimuth"),
        albedo_sensitivity=sweep(p.albedo_sweep, "albedo"),
        nasa=nasa, annex=annex,
        ghi_nasa=model.weighted(p.ghi_nasa), ghi_annex=model.weighted(p.ghi_annex),
        poa_nasa=model.weighted([m.plane.total for m in nasa]),
        poa_annex=model.weighted([m.plane.total for m in annex]),
        poa_pvgis=model.weighted(p.poa_pvgis),
        north=north,
        reference_ratios=[m.transposition_factor for m in model.monthly(p.ghi, reference, points)],
        model_r_north=model.weighted([m.plane.total for m in north]) / annual.ghi_daily,
        model_r_reference=model.annual(p.ghi, reference, method.sweep_points) / annual.ghi_daily,
        climate=classify(p.ambient_c, p.precipitation_mm) if p.precipitation_mm else None)
