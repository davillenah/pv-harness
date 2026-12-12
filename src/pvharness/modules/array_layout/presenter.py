"""Presenter: layout study -> text of every template marker."""
from pvharness.core.formatting import bold, compact, grouped, number, row_pitch, table_row
from pvharness.modules.array_layout import notes
from pvharness.shared.geometry import row_depth_and_step
from pvharness.modules.array_layout.domain import LANDSCAPE_OPTION, PORTRAIT_OPTION, REFERENCE_OPTION

MINUS = "−"


def _signed_degrees(value):
    return number(value, 4).replace("-", MINUS)


class Presenter:
    def __init__(self, parameters, context, study, plan):
        self.plan = plan
        self.text = parameters.text
        self.context = context
        self.study = study

    def markers(self):
        values = self._inputs()
        values.update(self._options())
        values.update(self._adopted())
        values.update(TABLE_AREAS=self._areas(), TOTAL_COUNT=str(self.plan.count), ZONE_COUNT=str(len(self.plan.zones)), TOTAL_KWP=number(self.plan.kwp))
        return values

    def _areas(self):
        text = self.text["areas"]
        headers = text["headers"]
        rows = [table_row(z.id, z.name, text["mode"][z.mode], self.text["orientation_short"][z.orientation], z.count,
                          number(z.kwp), z.excluded) for z in self.plan.zones]
        table = "\n".join([table_row(*[bold(h) for h in headers]), "|" + "---|" * len(headers), *rows])
        return "\n\n".join([table, *notes.lines(self.context, self.study, self.plan)])

    def _inputs(self):
        c, g = self.context, self.context.geometry
        return {
            "AVAILABLE_LENGTH": compact(g.length_m), "AVAILABLE_WIDTH": compact(g.width_m),
            "STRIP_AREA": number(g.length_m * g.width_m, 0), "AZIMUTH": compact(c.azimuth), "TILT": compact(c.tilt),
            "MODULE_GAP_MM": compact(g.gap_m * 1000), "MOUNTING_TYPE": g.mounting_type,
            "MODULE_MODEL": c.model,
            "MODULE_POWER": number(c.module.pmax_w, 0), "MODULE_LENGTH_MM": grouped(c.module.length_m * 1000, 0),
            "MODULE_WIDTH_MM": grouped(c.module.width_m * 1000, 0),
            "MODULE_SIZE_MM": f"{c.module.length_m * 1000:.0f} × {c.module.width_m * 1000:.0f}",
            "LATITUDE": _signed_degrees(c.latitude), "LONGITUDE": _signed_degrees(c.longitude),
        }

    def _row(self, option):
        module, result = option.module, option.layout
        name = self.text["module_name"].format(length=f"{module.length_m * 1000:.0f}",
                                               width=f"{module.width_m * 1000:.0f}", power=f"{module.pmax_w:.0f}")
        return table_row(option.key, name, self.text["orientation_short"][option.orientation], result.count,
                         number(result.kwp), number(result.projected_width_m), number(result.overhang_m),
                         number(option.module_area_m2, 0), number(option.efficiency_pct, 1))

    def _options(self):
        options = self.study.options
        landscape, portrait = options[LANDSCAPE_OPTION].layout, options[PORTRAIT_OPTION].layout
        reference = options[REFERENCE_OPTION].layout
        share = landscape.kwp / portrait.kwp * 100 if portrait.kwp else None
        return {
            "ROWS_OPTIONS": "\n".join(self._row(o) for o in options.values()),
            "LANDSCAPE_OVERHANG": number(landscape.overhang_m),
            "LANDSCAPE_SHARE_PCT": number(share, 0),
            "PORTRAIT_OVERHANG": number(portrait.overhang_m),
            "REFERENCE_OVERHANG": number(reference.overhang_m), "REFERENCE_KWP": number(reference.kwp),
        }

    def _adopted(self):
        chosen = self.study.chosen
        result = chosen.layout
        return {
            "ADOPTED_OPTION": chosen.key,
            "ADOPTED_ORIENTATION": self.text["orientation_short"][chosen.orientation],
            "ADOPTED_COUNT": str(result.count), "ADOPTED_KWP": number(result.kwp),
            "ADOPTED_PITCH_MM": str(round(chosen.pitch_m * 1000)),
            "ADOPTED_OCCUPIED": number(result.occupied_length_m, 1),
            "ADOPTED_PROJECTED_WIDTH": number(result.projected_width_m),
            "ADOPTED_OVERHANG": number(result.overhang_m), "ADOPTED_RISE": number(self.study.high_edge_rise_m),
            "ADOPTED_AREA": number(chosen.module_area_m2, 0), "ADOPTED_SEGMENTS": str(result.segments),
            "ADOPTED_BREAKS": str(result.expansion_breaks), "ADOPTED_WALKWAYS": str(result.walkways),
            "ADOPTED_END_CLEARANCE": number(result.end_clearance_m),
            "ADOPTED_ROWS": str(result.rows),
            "ADOPTED_ROW_PITCH": (row_pitch(row_depth_and_step(result, self.context.geometry)[1]) if result.rows > 1 else "–"),
        }
