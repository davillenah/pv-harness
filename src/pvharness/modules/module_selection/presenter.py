"""Presenter: selection -> text of every template marker."""
import math

from pvharness.core.formatting import compact, number, table_row

GRAVITY = 9.81
ROW_MARKERS = ("ROWS_CANDIDATES", "ROWS_INDIVIDUAL", "ROWS_GEOMETRY", "ROWS_RANKING", "ROWS_ADMISSIBILITY",
               "ROWS_ELECTRICAL", "ROWS_MECHANICAL", "LIST_SOURCES")


class Presenter:
    def __init__(self, parameters, tilt_deg, selection):
        self.p = parameters
        self.tilt = tilt_deg
        self.selection = selection
        self.text = parameters.text
        self.candidates = {c.id: c for c in parameters.candidates}

    def markers(self):
        values = self._rows()
        values.update(self._inputs())
        values.update(self._selected())
        return values

    def _yes_no(self, flag):
        return self.text["yes"] if flag else self.text["no"]

    def _rows(self):
        out = {name: [] for name in ROW_MARKERS}
        for candidate in self.p.candidates:
            for name, row in self._candidate_rows(candidate, self.selection.evaluations[candidate.id]):
                out[name].append(row)
        for position, key in enumerate(self.selection.ranking, 1):
            result = self.selection.evaluations[key]
            out["ROWS_RANKING"].append(table_row(
                position, key, result.best or self.text["not_admissible"], result.count, number(result.kwp),
                number(self.candidates[key].weight_kg, 1), self._yes_no(result.eligible)))
        return {name: "\n".join(rows) for name, rows in out.items()}

    def _candidate_rows(self, c, result):
        """Yields (marker, table row) pairs for one candidate."""
        power = number(c.pmax_w, 0)
        yield "ROWS_CANDIDATES", table_row(
            c.id, c.brand, c.model, c.technology, power, number(c.length_m * 1000, 0), number(c.width_m * 1000, 0),
            number(c.thickness_m * 1000, 0), number(c.weight_kg, 1), number(c.efficiency_pct))
        portrait, landscape = result.layouts["Portrait"], result.layouts["Landscape"]
        yield "ROWS_INDIVIDUAL", table_row(c.id, power, portrait.count, number(portrait.kwp), landscape.count,
                                           number(landscape.kwp))
        for name, item in result.layouts.items():
            yield "ROWS_GEOMETRY", table_row(
                c.id, name, item.rows, number(item.projected_width_m), number(item.overhang_m),
                number(item.occupied_length_m), self._yes_no(item.admissible))
        yield from self._verification_rows(c, result)
        links = ", ".join(f"<{url}>" for url in c.urls)
        yield "LIST_SOURCES", self.text["source_line"].format(id=c.id, brand=c.brand, source=c.source, url=links)

    def _verification_rows(self, c, result):
        e = result.electrical
        status = [self.text["status"][state] for state in c.checks.values()]
        yield "ROWS_ADMISSIBILITY", table_row(
            c.id, *status, c.max_voltage_v, self.text["complete" if e else "incomplete"],
            self._yes_no(result.eligible))
        if e:
            yield "ROWS_ELECTRICAL", table_row(
                c.id, number(c.voc_v), number(c.vmp_v), number(c.isc_a), number(e.tc_max, 1), number(e.voc_cold, 1),
                number(e.vmp_hot, 1), number(e.isc_d, 1), e.n1500, e.n1000)
        pressure = c.weight_kg * GRAVITY / (c.length_m * c.width_m) / 1000
        numeric = isinstance(c.test_load_pa, (int, float))
        load = number(c.test_load_pa, 0) if numeric else c.test_load_pa
        yield "ROWS_MECHANICAL", table_row(c.id, number(c.weight_kg, 1), number(pressure, 3), load)

    def _inputs(self):
        g, k = self.p.geometry, self.p.conditions
        return {
            "AVAILABLE_LENGTH": compact(g.length_m), "AVAILABLE_WIDTH": compact(g.width_m),
            "MOUNTING_TYPE": g.mounting_type, "MODULE_GAP_MM": compact(g.gap_m * 1000), "TILT": compact(self.tilt),
            "MAX_OVERHANG": number(g.max_overhang_m), "MAX_ROWS": str(g.max_rows),
            "MANUAL_REMOVED_MODULES": str(g.modules_removed), "MARKET": self.p.market,
            "END_CLEARANCE_MIN": number(g.allowance.end_clearance_min_m),
            "RAIL_SEGMENT_MAX": compact(g.allowance.rail_segment_max_m),
            "EXPANSION_GAP_MM": compact(g.allowance.expansion_break_gap_m * 1000),
            "WALKWAY_COUNT": str(g.allowance.walkway_count), "WALKWAY_WIDTH": number(g.allowance.walkway_width_m),
            "SYSTEM_VOLTAGE": str(k.system_voltage_v), "ALT_VOLTAGE": str(k.alternative_voltage_v),
            "AMBIENT_MAX": compact(k.ambient_max_c), "AMBIENT_MIN": compact(k.ambient_min_c),
            "IRRADIANCE": compact(k.irradiance_w_m2), "CURRENT_FACTOR": compact(k.current_factor),
            "SAFETY_FACTOR": compact(k.load_safety_factor),
        }

    def _selected(self):
        key = self.selection.selected
        c, result = self.candidates[key], self.selection.evaluations[key]
        chosen = result.layouts[result.best]
        ties = [v for v in self.selection.evaluations.values() if v.eligible and math.isclose(v.kwp, result.kwp)]
        return {
            "SELECTED_ID": key, "SELECTED_BRAND": c.brand, "SELECTED_MODEL": c.model,
            "SELECTED_TECHNOLOGY": c.technology, "SELECTED_POWER": number(c.pmax_w, 0),
            "SELECTED_LENGTH": number(c.length_m * 1000, 0), "SELECTED_WIDTH": number(c.width_m * 1000, 0),
            "SELECTED_THICKNESS": number(c.thickness_m * 1000, 0), "SELECTED_WEIGHT": number(c.weight_kg, 1),
            "SELECTED_EFFICIENCY": number(c.efficiency_pct), "SELECTED_CONFIGURATION": result.best,
            "SELECTED_COUNT": str(chosen.count), "SELECTED_KWP": number(chosen.kwp),
            "SELECTED_USE_PCT": number(chosen.length_use_pct, 1), "SELECTED_OVERHANG": number(chosen.overhang_m),
            "SELECTED_END_CLEARANCE": number(chosen.end_clearance_m), "TIE_COUNT": str(len(ties)),
            "REMOVED_MODULES": str(chosen.removed), "SELECTED_SEGMENTS": str(chosen.segments),
            "SELECTED_BREAKS": str(chosen.expansion_breaks), "SELECTED_WALKWAYS": str(chosen.walkways),
        }
