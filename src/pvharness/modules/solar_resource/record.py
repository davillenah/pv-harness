"""Adapter: study -> calculation record.

The key names are the ones the legacy memos (FV-MC-03, 05, 06, 09, 12) read, kept in Spanish on
purpose until those memos are migrated.
"""


def _month(parameters, index, month):
    basics = month.basics
    return dict(mes=parameters.text["month_short"][index], n=basics.day_number, delta=basics.declination,
                ws=basics.sunset_angle, N=month.day_length, Ho=basics.extraterrestrial, H=basics.ghi,
                KT=basics.clearness, Kd=basics.diffuse_fraction, Hd=basics.diffuse, Hb=month.beam_horizontal,
                Rb=month.beam_factor, Rb_cerrado_g0=month.beam_factor_closed, HT=month.plane.total,
                R=month.transposition_factor, HT_directa=month.plane.beam, HT_difusa=month.plane.sky,
                HT_reflejada=month.plane.ground, HT_cerrado_g0=month.plane_closed_total)


def build(parameters, study):
    p, annual, best = parameters, study.annual, study.optimum
    totals = [m.plane.total for m in study.months]
    names = p.text["month_short"]
    period = f"{p.meteo['period_start']}-{p.meteo['period_end']}"
    return {
        "entrada": dict(phi=p.latitude, lon=p.longitude, lref=p.standard_meridian, beta=p.plane.tilt,
                        az_geo=p.plane.azimuth, gamma_duffie=-p.plane.azimuth, rho=p.plane.albedo,
                        dm=list(p.method.days_per_month), fuente_H=f"{p.meteo['source']} {period}",
                        H_base=list(p.ghi), H_anexo=list(p.ghi_annex)),
        "mensual": [_month(p, i, m) for i, m in enumerate(study.months)],
        "anual": dict(H_dia=annual.ghi_daily, HT_dia=annual.poa_daily, H_anio=annual.ghi_daily * 365,
                      HT_anio=annual.poa_daily * 365, R=annual.transposition_factor,
                      ganancia_pct=(annual.transposition_factor - 1) * 100,
                      mes_critico=names[annual.worst], HT_critico=totals[annual.worst],
                      mes_max=names[annual.peak], HT_max=totals[annual.peak],
                      HT_dia_media_aritmetica=annual.poa_mean, H_media_aritmetica=annual.ghi_mean,
                      Rb_anual=annual.beam_factor, Rb_anual_calendario=annual.beam_factor_calendar),
        "optimo": dict(HT_dia=best.value, beta=float(best.tilt), az=float(best.azimuth),
                       H_T_dia_en_grilla=float(best.grid.max())),
        "P_pct": study.utilization_pct,
        "sens_beta": study.tilt_sensitivity, "sens_az": study.azimuth_sensitivity,
        "sens_rho": study.albedo_sensitivity,
        "contraste": dict(H_NASA=study.ghi_nasa, H_PVGIS=annual.ghi_daily, H_ANEXO=study.ghi_annex,
                          HT_ANEXO=study.poa_annex, HT_mensual_ANEXO=[m.plane.total for m in study.annex],
                          HT_NASA=study.poa_nasa, HT_PVGIS_modelo=annual.poa_daily, HT_PVGIS_oficial=study.poa_pvgis,
                          HT_mensual_NASA=[m.plane.total for m in study.nasa], HT_mensual_PVGIS_modelo=totals,
                          HT_mensual_PVGIS_oficial=list(p.poa_pvgis)),
        "validacion_g0": dict(HT_horario_az0=[m.plane.total for m in study.north],
                              HT_cerrado=[m.plane_closed_total for m in study.north]),
        "anexo_II_R_beta30": dict(az0=p.reference["annual_r_azimuth_0"], az30=p.reference["annual_r_azimuth_30"]),
        "R_modelo_az0": study.model_r_north,
        "R_modelo_az30": study.model_r_reference,
        "R_mensual_b30_a30": study.reference_ratios,
        "R_prom_b30_a30_aritmetico": sum(study.reference_ratios) / 12,
    }
