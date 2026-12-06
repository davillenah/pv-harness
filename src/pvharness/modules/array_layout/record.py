"""Adapter: study -> calculation record."""


def _option(text, option):
    module, result = option.module, option.layout
    return dict(name=text["module_name"].format(length=f"{module.length_m * 1000:.0f}",
                                                  width=f"{module.width_m * 1000:.0f}", power=f"{module.pmax_w:.0f}"),
                length_m=module.length_m, width_m=module.width_m, power_w=module.pmax_w,
                orientation=text["orientation_long"][option.orientation], modules=result.count, pitch_m=option.pitch_m,
                kwp=result.kwp, projected_width_m=result.projected_width_m, overhang_m=result.overhang_m,
                module_area_m2=option.module_area_m2, efficiency_pct=option.efficiency_pct)


def build(parameters, context, study, plan):
    chosen, geometry = study.chosen, context.geometry
    return dict(layouts={k: _option(parameters.text, o) for k, o in study.options.items()},
                adopted=study.adopted, dc_kwp=plan.kwp, modules=plan.count, tilt_deg=context.tilt,
                azimuth_deg=int(context.azimuth), structure_length_m=geometry.length_m, structure_width_m=geometry.width_m, gap_m=geometry.gap_m,
                pitch_m=chosen.pitch_m, projected_width_m=chosen.layout.projected_width_m, overhang_m=chosen.layout.overhang_m,
                modules_area_m2=plan.module_area_m2, high_edge_rise_m=study.high_edge_rise_m,
                occupied_length_m=chosen.layout.occupied_length_m)
