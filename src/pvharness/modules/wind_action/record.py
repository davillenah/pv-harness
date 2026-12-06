"""Adapter: study -> calculation record."""


def build(parameters, array, study):
    zones = {k: dict(c_max=z.cmax, c_min_case0=z.cmin0, c_min_case1=z.cmin1, pressure_down_kpa=z.down_kpa, suction_case0_kpa=z.suction0_kpa,
                     suction_case1_kpa=z.suction1_kpa, suction_envelope_kpa=z.envelope_kpa) for k, z in study.zones.items()}
    return dict(speed_m_s=parameters.climate.speed_m_s, Kz=study.kz, Ke=study.ke, velocity_pressure_n_m2=study.qh_n_m2, zones=zones,
                service_divisor=parameters.climate.service_divisor, height_ratio=study.validity.height_ratio,
                total_area_m2=array.total_area_m2, uplift_kn=study.uplift_kn, uplift_open_kn=study.uplift_open_kn,
                downforce_kn=study.downforce_kn, dead_load_kpa=study.dead_load_kpa, dead_load_kn=study.dead_load_kn,
                friction_kn=study.friction_kn, horizontal_kn=study.horizontal_kn, line_uplift=study.line_uplift,
                line_down=study.line_down, eccentricity_m=study.eccentricity_m, overturning_knm_m=study.overturning_knm_m,
                reactions=list(study.reactions), angle_sensitivity=list(study.sensitivity), exposure_q=study.exposure_q)
