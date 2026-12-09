"""Plugin facade of the design basis: it checks the data and publishes them for every study."""
from dataclasses import asdict, replace
from pathlib import Path

from pvharness.contracts.envelope import Output
from pvharness.core import language
from pvharness.core.formatting import compact, number
from pvharness.core.module import Module
from pvharness.core.storage import read_json
from pvharness.modules.design_basis import parameters
from pvharness.shared import basis


def words():
    return read_json(Path(__file__).parent / f"words.{language.current()}.json")


def geometry_data(geometry):
    data = asdict(geometry)
    if geometry.spacing is None:
        del data["spacing"]
    return data


class DesignBasisModule(Module):
    def parse(self, raw):
        return parameters.parse(raw)

    def compute(self, p, requirements):
        """The site data that row spacing needs complete the structure; nothing else is calculated."""
        spacing = p.geometry.spacing
        if spacing is None:
            return p
        spacing = replace(spacing, latitude=requirements.get("site.latitude"), azimuth=requirements.get("array.azimuth"))
        return replace(p, geometry=replace(p.geometry, spacing=spacing))

    def outputs(self, p, results):
        p = results
        return [Output("structure.geometry", geometry_data(p.geometry), "-", "input"),
                Output("design.conditions", asdict(p.conditions), "-", "input"),
                *self._site(p)]

    @staticmethod
    def _site(p):
        found = []
        if p.load is not None:
            found.append(Output("load.profile", basis.load_profile(p.load), "kW", "input"))
        if p.grid is not None:
            found.append(Output("grid.profile", dict(p.grid), "-", "input"))
        if p.country is not None:
            found.append(Output("grid.country", p.country, "-", "input"))
        if p.posts is not None:
            found.append(Output("structure.posts", dict(p.posts), "-", "input"))
        return found

    @staticmethod
    def _site_markers(p, w):
        dash = w["dash"]
        grid = p.grid or {}
        return {"COUNTRY": p.country or dash, "LOAD_NAME": p.load.name if p.load else dash,
                "LOAD_POWER": compact(p.load.power_kw) if p.load else dash,
                "GRID_REQUIREMENT": grid.get("requirement", dash), "GRID_SPEC": grid.get("specification", dash),
                "LINE_VOLTAGE": compact(grid["line_voltage_v"]) if grid else dash}

    def markers(self, p, results):
        p = results
        g, a, k = p.geometry, p.geometry.allowance, p.conditions
        w = words()
        spacing = p.geometry.spacing
        if spacing is None:
            row = w["rows_coplanar"]
        elif spacing.pitch_m is not None:
            row = w["rows_pitch"].format(pitch=number(spacing.pitch_m))
        else:
            row = w["rows_hours"].format(hours=compact(spacing.no_shade_hours))
        limit = "" if k.inverter_vdc_max_v is None else w["equipment_limit_row"].format(limit=compact(k.inverter_vdc_max_v))
        loads = [w["dash"] if v is None else compact(v) for v in (k.design_load_front_pa, k.design_load_rear_pa)]
        return {
            "AVAILABLE_LENGTH": compact(g.length_m), "AVAILABLE_WIDTH": compact(g.width_m),
            "MOUNTING_TYPE": g.mounting_type, "MODULE_GAP_MM": compact(g.gap_m * 1000),
            "MAX_OVERHANG": number(g.max_overhang_m), "MAX_ROWS": str(g.max_rows),
            "MANUAL_REMOVED_MODULES": str(g.modules_removed), "ROW_SPACING": row,
            "END_CLEARANCE_MIN": number(a.end_clearance_min_m), "RAIL_SEGMENT_MAX": compact(a.rail_segment_max_m),
            "EXPANSION_GAP_MM": compact(a.expansion_break_gap_m * 1000), "WALKWAY_COUNT": str(a.walkway_count),
            "WALKWAY_WIDTH": number(a.walkway_width_m),
            "AMBIENT_MAX": compact(k.ambient_max_c), "AMBIENT_MIN": compact(k.ambient_min_c),
            "IRRADIANCE": compact(k.irradiance_w_m2), "CURRENT_FACTOR": compact(k.current_factor),
            "COLD_CELL": compact(k.cold_cell_c), "PEAK_IRRADIANCE": compact(k.peak_irradiance_w_m2),
            "SYSTEM_VOLTAGE": str(k.system_voltage_v), "ALT_VOLTAGE": str(k.alternative_voltage_v),
            "SAFETY_FACTOR": compact(k.load_safety_factor), "VOC_MARGIN": compact(k.voc_irradiance_margin_pct),
            "EQUIPMENT_LIMIT": limit, "DESIGN_LOAD_FRONT": loads[0], "DESIGN_LOAD_REAR": loads[1],
            "MOUNTING_RISE": compact(k.mounting_temperature_rise_c), "NMOT_AMBIENT": compact(k.nmot_ambient_c),
            "NMOT_IRRADIANCE": compact(k.nmot_irradiance_w_m2), "STC_CELL": compact(k.stc_cell_c),
            **self._site_markers(p, w),
            "THERMAL_MODEL": w["thermal_model"][k.thermal_model], "WIND_SPEED": compact(k.wind_speed_m_s),
        }

    def serialize(self, p, results):
        p = results
        return dict(geometry=geometry_data(p.geometry), conditions=asdict(p.conditions), country=p.country,
                    grid=p.grid, load=basis.load_profile(p.load) if p.load else None)
