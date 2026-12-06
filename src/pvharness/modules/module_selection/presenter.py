"""Presenter: selection -> text of every template marker."""
import math
from pathlib import Path

from pvharness.core import clauses, language
from pvharness.core.formatting import compact, number, table_row
from pvharness.core.storage import read_json
from pvharness.modules.module_selection.domain import mechanical_capacity

GRAVITY = 9.81  # m/s2, standard gravity
ROW_MARKERS = ("ROWS_CANDIDATES", "ROWS_INDIVIDUAL", "ROWS_GEOMETRY", "ROWS_RANKING", "ROWS_ADMISSIBILITY",
               "ROWS_ELECTRICAL", "ROWS_MECHANICAL", "ROWS_SAFETY", "LIST_SOURCES")


def words():
    """Generic wording of the report in its language."""
    return read_json(Path(__file__).parent / f"words.{language.current()}.json")


class Presenter:
    def __init__(self, parameters, tilt_deg, selection):
        self.p = parameters
        self.tilt = tilt_deg
        self.selection = selection
        self.text = parameters.text
        self.words = words()
        self.candidates = {c.id: c for c in parameters.candidates}
        self.names = next(iter(selection.evaluations.values())).layouts.keys()

    def markers(self):
        values = self._rows()
        values.update(self._inputs())
        values.update(self._selected())
        values.update(self._wording(values))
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
        rows = {name: "\n".join(rows) for name, rows in out.items()}
        rows["HEAD_INDIVIDUAL"] = self._individual_head()
        rows["ROWS_ORIENTATIONS"] = self._orientation_rows()
        return rows

    def _individual_head(self):
        label = self.words["individual"]
        titles = [label["id"], label["power"]]
        for name in self.names:
            titles += [label["modules"].format(name=name), label["kwp"].format(name=name)]
        return table_row(*titles) + "\n" + table_row(*["------"] + ["------:"] * (len(titles) - 1))

    def _orientation_rows(self):
        rows = [table_row(*self.words["orientation_headers"]), table_row("---", "---")]
        for name in self.names:
            rows.append(table_row(name, self.words["orientations"].get(name, self.words["no_description"])))
        return "\n".join(rows)

    def _candidate_rows(self, c, result):
        """Yields (marker, table row) pairs for one candidate."""
        power = number(c.pmax_w, 0)
        yield "ROWS_CANDIDATES", table_row(
            c.id, c.brand, c.model, c.technology, power, number(c.length_m * 1000, 0), number(c.width_m * 1000, 0),
            number(c.thickness_m * 1000, 0), number(c.weight_kg, 1), number(c.efficiency_pct))
        cells = [c.id, power]
        for name in self.names:
            cells += [result.layouts[name].count, number(result.layouts[name].kwp)]
        yield "ROWS_INDIVIDUAL", table_row(*cells)
        for name, item in result.layouts.items():
            yield "ROWS_GEOMETRY", table_row(
                c.id, name, item.rows, number(item.projected_width_m), number(item.overhang_m),
                number(item.occupied_length_m), self._yes_no(item.admissible))
        yield from self._verification_rows(c, result)
        yield "ROWS_SAFETY", self._safety_row(c)
        links = ", ".join(f"<{url}>" for url in c.urls)
        yield "LIST_SOURCES", self.text["source_line"].format(id=c.id, brand=c.brand, source=c.source, url=links)

    def _safety_row(self, c):
        dash = self.words["dash"]
        shown = lambda value, digits=1: dash if value is None else number(value, digits)
        return table_row(c.id, c.iec61730_class or dash, dash if c.bypass_diodes is None else c.bypass_diodes,
                         shown(c.degradation_first_year_pct), shown(c.degradation_annual_pct, 2),
                         shown(c.product_warranty_years, 0), shown(c.performance_warranty_years, 0))

    def _verification_rows(self, c, result):
        e = result.electrical
        status = [self.text["status"][state] for state in c.checks.values()]
        yield "ROWS_ADMISSIBILITY", table_row(
            c.id, *status, c.max_voltage_v, self.text["complete" if e else "incomplete"],
            self._yes_no(result.eligible))
        if e:
            yield "ROWS_ELECTRICAL", table_row(
                c.id, number(c.voc_v), number(c.vmp_v), number(c.isc_a), number(e.tc_max, 1), number(e.voc_cold, 1),
                number(e.vmp_hot, 1), number(e.isc_d, 1), e.n_system, e.n_alternative)
        pressure = c.weight_kg * GRAVITY / (c.length_m * c.width_m) / 1000
        numeric = isinstance(c.test_load_pa, (int, float))
        load = number(c.test_load_pa, 0) if numeric else c.test_load_pa
        capacity = mechanical_capacity(c, self.p.conditions)
        shown = lambda value: self.words["dash"] if value is None else number(value, 0)
        yield "ROWS_MECHANICAL", table_row(c.id, number(c.weight_kg, 1), number(pressure, 3), load,
                                           shown(capacity["front"]), shown(capacity["rear"]))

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
            "SAFETY_FACTOR": compact(k.load_safety_factor), "NMOT_AMBIENT": compact(k.nmot_ambient_c),
            "NMOT_IRRADIANCE": compact(k.nmot_irradiance_w_m2), "STC_CELL": compact(k.stc_cell_c),
            "VOC_MARGIN": compact(k.voc_irradiance_margin_pct), "MOUNTING_RISE": compact(k.mounting_temperature_rise_c),
            "WIND_SPEED": compact(k.wind_speed_m_s), **self._thermal(k),
        }

    def _thermal(self, k):
        t = k.thermal
        return {"THERMAL_A": "-", "THERMAL_B": "-", "THERMAL_DT": "-", "THERMAL_SOURCE": "-"} if t is None else {
            "THERMAL_A": compact(t.a), "THERMAL_B": compact(t.b), "THERMAL_DT": compact(t.dt_c),
            "THERMAL_SOURCE": t.source}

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
            "SELECTED_ROW_STEP": number(getattr(chosen, "row_step_m", 0.0)),
        }

    def _wording(self, values):
        """Sentences that follow from the data of the project: the row spacing and the design loads."""
        spacing, k = self.p.geometry.spacing, self.p.conditions
        w = self.words
        if spacing:
            basis = (w["spacing_basis"]["pitch"] if spacing.pitch_m is not None
                     else w["spacing_basis"]["hours"].format(NO_SHADE_HOURS=compact(spacing.no_shade_hours)))
            values = {**values, "SPACING_BASIS": basis}
        method = "row_method_spaced" if spacing else "row_method_plain"
        out = clauses.render({"row_method": w["clauses"][method],
                              "cell_temperature": w["clauses"]["cell_" + k.thermal_model]}, values)
        declared = k.design_load_front_pa is not None or k.design_load_rear_pa is not None
        kind = "declared" if declared else "none"
        shown = lambda load: w["dash"] if load is None else number(load, 0)
        out["LOAD_BASIS"] = w["load_basis"][kind].format(DESIGN_LOAD_FRONT=shown(k.design_load_front_pa),
                                                         DESIGN_LOAD_REAR=shown(k.design_load_rear_pa))
        out["LOAD_WARNING"] = w["load_warning"][kind]
        names = {**w["check_names"], **self.text.get("check_names", {})}
        out.update({f"CHECK_NAME_{key.upper()}": value for key, value in names.items()})
        out["LIST_STANDARDS"] = "\n".join(f"- {line}" for line in self.text.get("standards", w["standards"]))
        return out
