"""Adapter: study -> calculation record with the keys read by the legacy memos."""


def build(parameters, array, study):
    zones = {k: dict(cmax=z.cmax, cmin0=z.cmin0, cmin1=z.cmin1, pmax=z.down_kpa, pmin0=z.suction0_kpa,
                     pmin1=z.suction1_kpa, pmin_env=z.envelope_kpa) for k, z in study.zones.items()}
    return dict(V=parameters.climate.speed_m_s, Kz=study.kz, Ke=study.ke, qh_N_m2=study.qh_n_m2, zones=zones,
                service_divisor=parameters.climate.service_divisor, h_over_L=study.validity.height_ratio,
                A_tot=array.total_area_m2, Fup_glob=study.uplift_kn, Fup_glob0=study.uplift_open_kn,
                Fdw_glob=study.downforce_kn, D_kPa=study.dead_load_kpa, D_kN=study.dead_load_kn,
                friccion_kN=study.friction_kn, Fh_normal_kN=study.horizontal_kn, w_up=study.line_uplift,
                w_dw=study.line_down, ecc=study.eccentricity_m, M_up=study.overturning_knm_m,
                reacciones=list(study.reactions), sens_angulo=list(study.sensitivity), q_exposicion=study.exposure_q)
