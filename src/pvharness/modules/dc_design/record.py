"""Adapter: study -> calculation record (key names kept for external consumers of the legacy files)."""


def _string(s):
    return dict(inv=s.inverter, mppt=s.mppt, id=s.id, n=s.modules, a=s.first, b=s.last, L=s.length_m,
                voc_cold=s.voc_cold_v, vmp_hot=s.vmp_hot_v, vmp_cold=s.vmp_cold_v, vmp_stc=s.vmp_stc_v, p_kwp=s.kwp,
                dv={f"{section:g}": dict(pct=value) for section, value in s.drops.items()})


def build(parameters, study):
    bounds = study.limits
    return dict(
        n_max_v=bounds.max_by_voltage, n_max_mppt=bounds.max_by_mppt, n_min_full=bounds.min_full_load,
        n_min_mppt=bounds.min_mppt, strings=[_string(s) for s in study.strings], sec_adoptada=study.section_mm2,
        sec_lim={f"{section:g}": value for section, value in study.worst_drop.items()},
        isc_d=study.design_current_a, iz=study.ampacity_a,
        mppt=[dict(inv=c.inverter, mppt=c.mppt, modulos=c.modules, kwp=c.kwp, imp=c.imp_a, isc=c.isc_a)
              for c in study.channels],
        p_inv_kwp=max(sum(s.kwp for s in study.strings if s.inverter == i) for i in {s.inverter for s in study.strings}),
        perd_dc_pct=study.loss_pct)
