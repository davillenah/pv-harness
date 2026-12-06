"""Presenter: fit -> text of every template marker."""
from pathlib import Path

from pvharness.core import clauses, language
from pvharness.core.formatting import compact, number, table_row
from pvharness.core.storage import read_json
from pvharness.modules.module_fit import domain
from pvharness.shared.geometry import row_depth_and_step

ROW_MARKERS = ("ROWS_CANDIDATES", "ROWS_FIT", "ROWS_MEASURES", "LIST_FIT")


def words():
    """Generic wording of the report in its language."""
    return read_json(Path(__file__).parent / f"words.{language.current()}.json")


class Presenter:
    def __init__(self, parameters, results):
        self.p = parameters
        self.results = results
        self.words = words()
        self.names = list(next(iter(results.fits.values())))

    def markers(self):
        values = self._rows()
        values.update(self._inputs())
        values.update(self._counts())
        values.update(self._wording(values))
        return values

    def _yes_no(self, flag):
        return self.words["yes" if flag else "no"]

    def _rows(self):
        out = {name: [] for name in ROW_MARKERS}
        for c in self.p.candidates:
            out["ROWS_CANDIDATES"].append(self._candidate_row(c))
            for name, item in self.results.fits[c.id].items():
                out["ROWS_FIT"].append(self._fit_row(c, name, item))
                out["ROWS_MEASURES"].append(self._measures_row(c, name, item))
                out["LIST_FIT"].append("- " + self._sentence(c, name, item))
        rows = {name: "\n".join(rows) for name, rows in out.items()}
        rows["ROWS_ORIENTATIONS"] = self._orientation_rows()
        return rows

    def _orientation_rows(self):
        rows = [table_row(*self.words["orientation_headers"]), table_row("---", "---")]
        for name in self.names:
            rows.append(table_row(name, self.words["orientations"].get(name, self.words["no_description"])))
        return "\n".join(rows)

    @staticmethod
    def _candidate_row(c):
        return table_row(c.id, c.brand, c.model, c.technology, number(c.pmax_w, 0), number(c.length_m * 1000, 0),
                         number(c.width_m * 1000, 0), number(c.thickness_m * 1000, 0), number(c.weight_kg, 1))

    def _fit_row(self, c, name, item):
        return table_row(c.id, name, item.rows, item.per_row, item.count, number(item.kwp),
                         self._yes_no(item.admissible))

    def _measures_row(self, c, name, item):
        _, step = row_depth_and_step(item, self.p_geometry)
        return table_row(c.id, name, number(step), number(item.projected_width_m), number(item.overhang_m),
                         number(item.occupied_length_m), number(item.length_use_pct, 1),
                         number(item.end_clearance_m), item.removed)

    def _sentence(self, c, name, item):
        """N modules of L x W mm fit in R rows of K, or the statement that none does."""
        text = self.words["sentence"]["fits" if item.admissible else "does_not_fit"]
        return text.format(id=c.id, orientation=name, count=item.count, length=number(c.length_m * 1000, 0),
                           width=number(c.width_m * 1000, 0), rows=item.rows, per_row=item.per_row,
                           projected=number(item.projected_width_m), overhang=number(item.overhang_m),
                           end=number(item.end_clearance_m))

    @property
    def p_geometry(self):
        return self.results.geometry

    def _inputs(self):
        g = self.results.geometry
        return {
            "AVAILABLE_LENGTH": compact(g.length_m), "AVAILABLE_WIDTH": compact(g.width_m),
            "MOUNTING_TYPE": g.mounting_type, "MODULE_GAP_MM": compact(g.gap_m * 1000),
            "TILT": compact(self.results.tilt_deg), "MAX_OVERHANG": number(g.max_overhang_m),
            "MAX_ROWS": str(g.max_rows), "MANUAL_REMOVED_MODULES": str(g.modules_removed),
            "END_CLEARANCE_MIN": number(g.allowance.end_clearance_min_m),
            "RAIL_SEGMENT_MAX": compact(g.allowance.rail_segment_max_m),
            "EXPANSION_GAP_MM": compact(g.allowance.expansion_break_gap_m * 1000),
            "WALKWAY_COUNT": str(g.allowance.walkway_count), "WALKWAY_WIDTH": number(g.allowance.walkway_width_m),
        }

    def _counts(self):
        candidates, combinations, admissible = domain.totals(self.results.fits)
        return {"CANDIDATE_COUNT": str(candidates), "COMBINATION_COUNT": str(combinations),
                "ADMISSIBLE_COUNT": str(admissible), "ORIENTATION_COUNT": str(len(self.names))}

    def _wording(self, values):
        """Sentences that follow from the data of the project: how the rows are spaced."""
        spacing, w = self.results.geometry.spacing, self.words
        if spacing:
            basis = (w["spacing_basis"]["pitch"] if spacing.pitch_m is not None
                     else w["spacing_basis"]["hours"].format(NO_SHADE_HOURS=compact(spacing.no_shade_hours)))
            values = {**values, "SPACING_BASIS": basis}
        method = "row_method_spaced" if spacing else "row_method_plain"
        return clauses.render({"row_method": w["clauses"][method]}, values)
