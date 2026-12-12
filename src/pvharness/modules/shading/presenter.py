"""Presenter: shading study -> text of every template marker."""
import math

from pvharness.core import language
from pvharness.core.formatting import compact, join_and, latex, number, table_row


class Presenter:
    def __init__(self, parameters, inputs, study):
        self.p, self.inputs, self.study = parameters, inputs, study

    def markers(self):
        p, site, study = self.p, self.inputs.site, self.study
        low, high = (study.heights[h] for h in p.estimated_heights_m)
        worst = study.heights[max(p.heights_m)]
        review = study.heights[p.estimated_heights_m[1] if len(p.heights_m) < 2 else sorted(p.heights_m)[1]]
        distances = [math.hypot(o.x_m, o.y_m) for o in p.obstacles]
        values = {
            "MODULE_COUNT": str(site.module_count), "STRUCTURE_LENGTH": compact(site.structure_length_m),
            "STRUCTURE_HEIGHT": compact(p.structure_height_m), "TILT": compact(site.tilt),
            "AZIMUTH": compact(site.azimuth), "ROW_BEARING": compact(site.row_bearing),
            "MODULE_SIZE_MM": f"{self.inputs.length_m * 1000:.0f} × {self.inputs.width_m * 1000:.0f}",
            "ORIENTATION_DETAIL": p.text["orientation"][self.inputs.configuration],
            "EDGE_RISE": number(self.inputs.rise_m), "CHORD": number(self.inputs.chord_m, 3),
            "OBSTACLE_COUNT": str(len(p.obstacles)),
            "OBSTACLE_DISTANCES": join_and(number(d, 0) for d in distances),
            "B0": latex(number(p.incidence_b0)), "B0_PLAIN": number(p.incidence_b0),
            "WINTER_ELEVATION": number(study.winter_elevation, 1),
            "SUN_HIGH": number(study.winter_elevation, 0),
            "SUN_LOW": number(study.winter_elevation - p.low_sun_margin_deg, 0),
            "INCIDENCE_PCT": number(study.incidence_pct, 1), "ROW_LOSS": "0",
            "HEIGHT_LOW": compact(low.height_m), "HEIGHT_HIGH": compact(high.height_m),
            "LOSS_LOW": number(low.loss_pct, 1), "LOSS_HIGH": number(high.loss_pct, 1),
            "HEIGHT_WORST": compact(worst.height_m), "LOSS_WORST": number(worst.loss_pct, 1),
            "HEIGHT_REVIEW": compact(review.height_m), "LAST_MODULE_REVIEW": str(review.last_module), "AFFECTED_REVIEW": str(review.affected),
        }
        values["ROWS_HEIGHTS"] = "\n".join(
            table_row(f"{compact(r.height_m)} m", f"{number(r.loss_pct)} %",
                      f"{r.affected} {language.word('of')} {site.module_count}") for r in study.heights.values())
        values["ROWS_DISTANCES"] = "\n".join(
            table_row(f"{compact(h)} m", f"{number(a, 1)} m", f"{number(b, 1)} m") for h, a, b in study.distances)
        values.update(p.text["site"])
        return values
