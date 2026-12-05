"""Spanish texts of the report. Phrases that carry project wording come from the inputs."""
import math

from pvharness.core.formatting import bold, compact, number, table_row
from pvharness.modules.shading_wallace import domain
from pvharness.modules.shading_wallace.parameters import COLUMNS

MINUS = "−"


def _signed(value, decimals):
    return number(value, decimals).replace("-", MINUS)


class Presenter:
    def __init__(self, parameters, requirements, study):
        self.p, self.r, self.study = parameters, requirements, study
        self.text = parameters.text
        self.facts = self._facts()

    def _obstacles(self):
        rows = []
        for obstacle in self.r["shading.obstacles"]:
            rows.append(dict(name=obstacle["name"], x=_signed(obstacle["x_m"], 1), y=_signed(obstacle["y_m"], 1),
                             radius=compact(obstacle["radius_m"]),
                             distance=number(math.hypot(obstacle["x_m"], obstacle["y_m"]), 0)))
        return rows

    def _facts(self):
        study, p = self.study, self.p
        heights = list(study.heights)
        first, second = (study.heights[h] for h in (p.highlight_heights_m[0], p.highlight_heights_m[-1]))
        ratios = [r.loss_pct / r.ray_tracing_pct for r in study.heights.values() if r.ray_tracing_pct > 0]
        names = [compact(h) for h in heights]
        losses = [study.heights[h].loss_pct for h in heights]
        affected = study.groups[max(first.affected_groups, 1) - 1][1]
        return dict(
            latitude=_signed(self.r["site.latitude"], 4), tilt=compact(self.r["array.tilt"]),
            azimuth=compact(self.r["array.azimuth"]), table_tilt=compact(p.table.tilt_deg),
            table_azimuth=compact(p.table.azimuth_deg), length=compact(self.r["structure.geometry"]["length_m"]),
            groups=len(study.groups), group_size=round(self.r["layout.module_count"] / len(study.groups)),
            heights=", ".join(names[:-1]) + f" {self.text['and_word']} {names[-1]}" if len(names) > 1 else names[0],
            declinations=", ".join(("+" if d > 0 else "") + _signed(d, 2).rstrip("0").rstrip(",.")
                                   for d in p.declinations),
            total=number(study.table_total, 1), loss_min=number(min(losses), 1), loss_max=number(max(losses), 1),
            highlight=compact(p.highlight_heights_m[0]), first_group=number(first.by_group[0], 0),
            second_highlight=compact(p.highlight_heights_m[-1]), affected_groups=first.affected_groups,
            affected_modules=affected, second_affected=second.affected_groups,
            ratio_min=number(min(ratios), 1) if ratios else "–", ratio_max=number(max(ratios), 1) if ratios else "–",
            validation=number(study.validation_pct), published=number(p.validation.published_pct),
            difference=number(abs(study.validation_pct - p.validation.published_pct), 1))

    def _fill(self, text, **extra):
        return text.format(**dict(self.facts, **extra))

    def _table(self, headers, rows, alignment=None):
        marks = alignment or ["---"] * len(headers)
        lines = [table_row(*[bold(self._fill(h)) for h in headers]), "|" + "|".join(marks) + "|"]
        return "\n".join(lines + [table_row(*row) for row in rows])

    def _reference(self):
        order = list(range(1, COLUMNS, 2)) + list(range(2, COLUMNS + 1, 2))
        rows = [[column] + [number(v) + " %" for v in self.p.table.columns[column]] for column in order]
        return self._table(self.text["reference_headers"], rows)

    def _groups(self):
        chosen = [self.study.heights[h] for h in self.p.highlight_heights_m]
        rows = [[f"{first}–{last}"] + [number(h.by_group[i]) + " %" for h in chosen]
                for i, (first, last, _) in enumerate(self.study.groups)]
        headers = [self.text["group_header"]] + [self.text["group_loss"].format(height=compact(h.height_m))
                                                 for h in chosen]
        return self._table(headers, rows, ["---"] + [":---:"] * len(chosen))

    def _group_comment(self):
        worst = self.study.heights[self.p.highlight_heights_m[-1]]
        clear = next((i for i, v in enumerate(worst.by_group, start=1) if v <= domain.NEGLIGIBLE_PCT), None)
        if clear is None:
            return self._fill(self.text["group_comment_all"])
        return self._fill(self.text["group_comment"], clear=clear)

    def _heights(self):
        of = self.text["of"]
        rows = [[compact(h) + " m", number(r.loss_pct) + " %", f"{r.affected_groups} {of} {len(self.study.groups)}"]
                for h, r in self.study.heights.items()]
        return self._table(self.text["height_headers"], rows, ["---", ":---:", ":---:"])

    def _comparison(self):
        rows = [[compact(h) + " m", number(r.ray_tracing_pct) + " %", number(r.loss_pct) + " %",
                 number(r.loss_pct / r.ray_tracing_pct, 1) if r.ray_tracing_pct > 0 else "–"]
                for h, r in self.study.heights.items()]
        return self._table(self.text["comparison_headers"], rows, ["---"] + [":---:"] * 3)

    def _pairs(self, headers, rows):
        return self._table(headers, [[self._fill(c) for c in row] for row in rows])

    def _results(self):
        rows = [[self.text["result_row"].format(height=compact(h)), number(r.loss_pct) + " %"]
                for h, r in self.study.heights.items()]
        rows.append([self._fill(self.text["result_affected"]), self._fill(self.text["result_affected_value"])])
        return self._table(self.text["pair_headers"], rows)

    def markers(self):
        paragraphs = ("survey_note", "obstruction", "note", "abacus", "abacus_comment", "table_intro", "profile_note", "validation",
                      "comparison_comment", "table_difference", "conclusion")
        values = {name.upper(): self._fill(self.text[name]) for name in paragraphs}
        obstacles = self._obstacles()
        data = self.text["data_rows"] + [[self.text["obstacles_label"], self.text["and_join"].join(
            self.text["obstacle_short"].format(**o) for o in obstacles)]]
        inputs = self.text["input_rows"] + [[o["name"], self.text["obstacle_long"].format(**o)] for o in obstacles]
        values.update(
            REGION=self.text["region"], OBSTACLE=self.text["obstacle"], OBSTACLES=self.text["obstacles"],
            LENGTH=self.facts["length"], GROUP_COUNT=str(self.facts["groups"]),
            TABLE_DATA=self._pairs(self.text["pair_headers"], data),
            TABLE_INPUT=self._pairs(self.text["pair_headers"], inputs), TABLE_REFERENCE=self._reference(),
            GROUP_COMMENT=self._group_comment(), TABLE_GROUPS=self._groups(), TABLE_HEIGHTS=self._heights(),
            TABLE_COMPARISON=self._comparison(), TABLE_RESULTS=self._results())
        return values
