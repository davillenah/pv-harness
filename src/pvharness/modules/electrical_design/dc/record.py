"""Adapter: study -> calculation record."""


def _string(s):
    return dict(inverter=s.inverter, mppt=s.mppt, id=s.id, modules=s.modules, first=s.first, last=s.last, length_m=s.length_m,
                voc_cold=s.voc_cold_v, vmp_hot=s.vmp_hot_v, vmp_cold=s.vmp_cold_v, vmp_stc=s.vmp_stc_v, kwp=s.kwp, section_mm2=s.section_mm2,
                drops={f"{section:g}": dict(pct=value) for section, value in s.drops.items()})


def build(parameters, study):
    bounds = study.limits
    return dict(
        max_by_voltage=bounds.max_by_voltage, max_by_mppt=bounds.max_by_mppt, min_full_load=bounds.min_full_load,
        min_mppt=bounds.min_mppt, strings=[_string(s) for s in study.strings], section_mm2=study.section_mm2,
        section_limits={f"{section:g}": value for section, value in study.worst_drop.items()},
        design_current_a=study.design_current_a, ampacity_a=study.ampacity_a,
        mppt=[dict(inverter=c.inverter, mppt=c.mppt, modules=c.modules, kwp=c.kwp, imp=c.imp_a, isc=c.isc_a)
              for c in study.channels],
        inverter_max_kwp=max(sum(s.kwp for s in study.strings if s.inverter == i) for i in {s.inverter for s in study.strings}),
        dc_loss_pct=study.loss_pct)
