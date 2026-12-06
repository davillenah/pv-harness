"""Adapter: study -> calculation record."""
from pvharness.modules.solar_resource.domain import surface_azimuth


def _month(parameters, index, month):
    basics = month.basics
    return dict(month=parameters.text["month_short"][index], n=basics.day_number, delta=basics.declination,
                ws=basics.sunset_angle, N=month.day_length, extraterrestrial=basics.extraterrestrial, H=basics.ghi,
                KT=basics.clearness, Kd=basics.diffuse_fraction, Hd=basics.diffuse, Hb=month.beam_horizontal,
                beam_factor=month.beam_factor, beam_factor_closed_g0=month.beam_factor_closed, HT=month.plane.total,
                transposition_factor=month.transposition_factor, HT_beam=month.plane.beam, HT_sky=month.plane.sky,
                HT_ground=month.plane.ground, HT_closed_g0=month.plane_closed_total)


def build(parameters, study):
    p, annual, best = parameters, study.annual, study.optimum
    totals = [m.plane.total for m in study.months]
    names = p.text["month_short"]
    period = f"{p.meteo['period_start']}-{p.meteo['period_end']}"
    return {
        "inputs": dict(phi=p.latitude, lon=p.longitude, standard_meridian=p.standard_meridian, tilt=p.plane.tilt,
                        azimuth_geographic=p.plane.azimuth, gamma_duffie=surface_azimuth(p.plane.azimuth), albedo=p.plane.albedo,
                        days_per_month=list(p.method.days_per_month), irradiation_source=f"{p.meteo['source']} {period}",
                        ghi_base=list(p.ghi), ghi_annex=list(p.ghi_annex)),
        "monthly": [_month(p, i, m) for i, m in enumerate(study.months)],
        "annual": dict(ghi_daily=annual.ghi_daily, poa_daily=annual.poa_daily, ghi_yearly=annual.ghi_daily * 365,
                      poa_yearly=annual.poa_daily * 365, transposition_factor=annual.transposition_factor,
                      gain_pct=(annual.transposition_factor - 1) * 100,
                      worst_month=names[annual.worst], worst_month_poa=totals[annual.worst],
                      best_month=names[annual.peak], best_month_poa=totals[annual.peak],
                      poa_daily_arithmetic=annual.poa_mean, ghi_arithmetic=annual.ghi_mean,
                      beam_factor_yearly=annual.beam_factor, beam_factor_calendar=annual.beam_factor_calendar),
        "optimum": dict(poa_daily=best.value, tilt=float(best.tilt), azimuth=float(best.azimuth),
                       grid_max_poa_daily=float(best.grid.max())),
        "utilisation_pct": study.utilization_pct,
        "tilt_sensitivity": study.tilt_sensitivity, "azimuth_sensitivity": study.azimuth_sensitivity,
        "albedo_sensitivity": study.albedo_sensitivity,
        "comparison": dict(ghi_nasa=study.ghi_nasa, ghi_pvgis=annual.ghi_daily, ghi_annex_daily=study.ghi_annex,
                          poa_annex=study.poa_annex, poa_monthly_annex=[m.plane.total for m in study.annex],
                          poa_nasa=study.poa_nasa, poa_pvgis_model=annual.poa_daily, poa_pvgis_official=study.poa_pvgis,
                          poa_monthly_nasa=[m.plane.total for m in study.nasa], poa_monthly_pvgis_model=totals,
                          poa_monthly_pvgis_official=list(p.poa_pvgis)),
        "g0_validation": dict(poa_hourly_azimuth_0=[m.plane.total for m in study.north],
                              poa_closed=[m.plane_closed_total for m in study.north]),
        "annex_ii_r_tilt_30": dict(az0=p.reference["annual_r_azimuth_0"], az30=p.reference["annual_r_azimuth_30"]),
        "model_r_azimuth_0": study.model_r_north,
        "model_r_azimuth_30": study.model_r_reference,
        "monthly_r_tilt30_azimuth30": study.reference_ratios,
        "mean_r_tilt30_azimuth30": sum(study.reference_ratios) / 12,
    }
