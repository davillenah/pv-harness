"""Adapter: study -> calculation record with the keys read by the legacy memos FV-MC-04 to 12."""


def _option(text, option):
    module, result = option.module, option.layout
    return dict(nombre=text["module_name"].format(length=f"{module.length_m * 1000:.0f}",
                                                  width=f"{module.width_m * 1000:.0f}", power=f"{module.pmax_w:.0f}"),
                L=module.length_m, W=module.width_m, P=module.pmax_w,
                orient=text["orientation_long"][option.orientation], n=result.count, pitch=option.pitch_m,
                kwp=result.kwp, ancho_proy=result.projected_width_m, vuelo=result.overhang_m,
                area_mod=option.module_area_m2, efic=option.efficiency_pct)


def build(parameters, context, study):
    chosen, geometry = study.chosen, context.geometry
    return dict(layouts={k: _option(parameters.text, o) for k, o in study.options.items()},
                adoptada=study.adopted, P_kWp=chosen.layout.kwp, n=chosen.layout.count, beta=context.tilt,
                acimut=int(context.azimuth), L_est=geometry.length_m, W_est=geometry.width_m, gap=geometry.gap_m,
                pitch=chosen.pitch_m, ancho_proy=chosen.layout.projected_width_m, vuelo=chosen.layout.overhang_m,
                area_modulos=chosen.module_area_m2, elev_borde=study.high_edge_rise_m,
                longitud_ocupada=chosen.layout.occupied_length_m)
