"""Plugin facade of the single-axis tracker geometry."""
from dataclasses import dataclass
from pathlib import Path

from pvharness.contracts.envelope import Output
from pvharness.core import language
from pvharness.core.errors import ParameterError
from pvharness.core.formatting import compact, number, table_row
from pvharness.core.module import Module
from pvharness.core.storage import read_json
from pvharness.modules.tracker_geometry import domain, figures, parameters
from pvharness.shared import hourly, tracker as axis
from pvharness.shared.orientation import ORIENTATIONS


@dataclass(frozen=True)
class Results:
    latitude_deg: float
    size: domain.ModuleSize
    orientation: object
    field: domain.Field
    tracking: domain.Tracking
    days: dict  # design day -> (declination, rotations)
    base_daily: tuple = ()  # kWh/m2 per day on the reference plane, month by month
    tracker_daily: tuple = ()  # the same on the tracker
    days_per_month: tuple = ()
    blocks: object = None  # results of the terrain blocks, or None on flat ground


def angle(value, digits=1):
    """An angle for a table: a negative zero is written as zero."""
    return number(round(value, digits) + 0.0, digits)


def words():
    return read_json(Path(__file__).parent / f"words.{language.current()}.json")


class TrackerGeometryModule(Module):
    def parse(self, raw):
        return parameters.parse(raw)

    def compute(self, p, requirements):
        size = domain.ModuleSize(float(requirements["pv_module.length"]), float(requirements["pv_module.width"]),
                                 float(requirements["pv_module.power"]))
        latitude = float(requirements["site.latitude"])
        orientation = next(o for o in ORIENTATIONS if o.name.lower() == p.orientation)
        placed = domain.field(size, orientation, p)
        if placed.gcr > 1 + 1e-9:
            raise ParameterError("tracker-geometry: the ground coverage ratio cannot exceed 1")
        tracking = domain.Tracking(p.axis_azimuth_deg, p.max_rotation_deg, p.backtracking, placed.gcr,
                                   p.axis_tilt_deg, p.cross_axis_slope_deg)
        days = {}
        for day in parameters.DAYS:
            declination = domain.day_declination(day, latitude)
            days[day] = (declination, domain.day_rotations(latitude, declination, tracking, p.hours))
        months = requirements["solar.monthly"]
        plane = hourly.Plane(latitude, float(requirements["array.tilt"]), float(requirements["array.azimuth"]),
                             float(requirements["array.albedo"]))
        orient = axis.orientation_of(p.axis_azimuth_deg, p.axis_tilt_deg, p.max_rotation_deg, placed.gcr,
                                     p.backtracking, p.cross_axis_slope_deg)
        base = tuple(hourly.daily_irradiation(month, plane) for month in months)
        moving = tuple(hourly.daily_irradiation(month, plane, orient) for month in months)
        blocks = None if p.terrain is None else domain.terrain_blocks(p.terrain, tracking, latitude, p.hours)
        return Results(latitude, size, orientation, placed, tracking, days, base, moving,
                       tuple(month["days"] for month in months), blocks)

    def outputs(self, p, results):
        f = results.field
        return [Output("tracker.pitch", f.pitch_m, "m"), Output("tracker.gcr", f.gcr, "-"),
                Output("tracker.max_rotation", p.max_rotation_deg, "deg", "input"),
                Output("tracker.modules_per_tracker", f.modules_per_tracker, "-"),
                Output("tracker.module_count", f.count, "-"), Output("tracker.dc_power", f.kwp, "kWp"),
                Output("layout.module_count", f.count, "-"), Output("layout.dc_power", f.kwp, "kWp"),
                Output("tracker.tracking", dict(axis_azimuth_deg=p.axis_azimuth_deg, axis_tilt_deg=p.axis_tilt_deg,
                                                max_rotation_deg=p.max_rotation_deg, gcr=f.gcr,
                                                backtracking=p.backtracking, cross_slope_deg=p.cross_axis_slope_deg),
                       "-", "input"),
                # the same names the array layout publishes: a tracker states those it can state truthfully
                Output("layout.pitch", f.pitch_m, "m"), Output("layout.configuration", results.orientation.name, "-"),
                Output("layout.frame", dict(origin="start of the tracker field", east="x", north="y",
                                            row_bearing_deg=p.axis_azimuth_deg, user_defined=False), "-"),
                Output("planes.loss", (1 - self._yearly(results.tracker_daily, results) / self._yearly(results.base_daily, results)) * 100, "%"),
                Output("planes.monthly_ratio", [m / b for m, b in zip(results.tracker_daily, results.base_daily)], "-")]

    @staticmethod
    def _terrain(p, w, results):
        """Blocks that follow the ground, after the rotation table: their slopes against the admissible ones."""
        if results.blocks is None:
            return ""
        t = w["terrain"]
        rows = [table_row(b.name, str(b.trackers), number(b.axis_slope_pct, 1), number(b.axis_tilt_deg, 1),
                          number(b.cross_slope_deg, 1), w["yes"] if b.axis_ok and b.cross_ok else w["no"],
                          str(b.backtracked_hours), number(b.max_shaded_pct, 1)) for b in results.blocks]
        failing = [b.name for b in results.blocks if not (b.axis_ok and b.cross_ok)]
        verdict = t["fail"].format(names=", ".join(failing)) if failing else t["pass"]
        intro = t["intro"].format(axis=number(p.terrain.max_axis_slope_pct, 1),
                                  cross=number(p.terrain.max_cross_slope_deg, 1), source=p.terrain.source)
        return "\n\n" + "\n".join([f"## {t['title']}", "", intro, "", "| " + " | ".join(t["headers"]) + " |",
                                    "|---|---:|---:|---:|---:|---|---:|---:|", *rows, "", verdict])

    @staticmethod
    def _yearly(daily, results):
        return sum(value * days for value, days in zip(daily, results.days_per_month))

    def markers(self, p, results):
        w, f = words(), results.field
        rows = [table_row(day_label, number(declination, 2), number(item.hour, 0), angle(item.ideal_deg),
                          angle(item.applied_deg), angle(item.surface_tilt_deg), number(item.shaded_pct, 1),
                          w["yes"] if item.backtracked else w["no"],
                          w["yes"] if item.limited else w["no"])
                for day, (declination, rotations) in results.days.items()
                for day_label in [w["days"][day]] for item in rotations]
        values = {
            "LATITUDE": compact(results.latitude_deg), "AXIS_AZIMUTH": compact(p.axis_azimuth_deg),
            "MAX_ROTATION": compact(p.max_rotation_deg), "ORIENTATION": w["orientations"][p.orientation],
            "MODULES_ACROSS": str(p.modules_across), "MODULE_GAP_MM": compact(p.module_gap_m * 1000),
            "TRACKER_LENGTH": compact(p.tracker_length_m), "END_CLEARANCE": number(p.end_clearance_m),
            "DRIVE_GAP": number(p.drive_gap_m), "TRACKER_GAP": number(p.tracker_gap_m),
            "AVAILABLE_LENGTH": compact(p.available_length_m), "AVAILABLE_WIDTH": compact(p.available_width_m),
            "COLLECTOR_WIDTH": number(f.collector_width_m), "PITCH": number(f.pitch_m), "GCR": number(f.gcr, 3),
            "MODULES_PER_ROW": str(f.modules_per_row), "MODULES_PER_TRACKER": str(f.modules_per_tracker),
            "TRACKERS_PER_LINE": str(f.trackers_per_line), "LINES": str(f.lines), "MODULE_COUNT": str(f.count),
            "DC_POWER": number(f.kwp), "MODULE_POWER": number(results.size.power_w, 0),
            "ROWS_ROTATION": "\n".join(rows) + self._terrain(p, w, results), "ROWS_IRRADIATION": self._irradiation_rows(w, results),
            "AXIS_TILT": compact(p.axis_tilt_deg), "CROSS_SLOPE": compact(p.cross_axis_slope_deg),
            "GAIN_PCT": number((self._yearly(results.tracker_daily, results) / self._yearly(results.base_daily, results) - 1) * 100, 1),
            "WIND_CLAUSE": self._wind(p, w),
            "BACKTRACKING_CLAUSE": w["backtracking"][str(p.backtracking).lower()],
            "STOW_CLAUSE": (w["stow"]["given"].format(angle=compact(p.stow_angle_deg))
                            if p.stow_angle_deg is not None else w["stow"]["none"]),
        }
        return values

    def _irradiation_rows(self, w, results):
        ratios = (m / b for m, b in zip(results.tracker_daily, results.base_daily))
        return "\n".join(table_row(name, number(b), number(m), number((r - 1) * 100, 1))
                         for name, b, m, r in zip(w["months"], results.base_daily, results.tracker_daily, ratios))

    @staticmethod
    def _wind(p, w):
        design, rated, limit = p.design_wind_speed_m_s, p.stow_rated_wind_speed_m_s, p.operating_wind_limit_m_s
        if design is None and rated is None and limit is None:
            return w["wind"]["none"]
        shown = lambda value: w["dash"] if value is None else compact(value)
        text = w["wind"]["given"].format(design=shown(design), rated=shown(rated), limit=shown(limit))
        if design is not None and rated is not None:
            text += " " + w["wind"]["below" if design <= rated else "above"]
        return text

    def serialize(self, p, results):
        f = results.field
        return dict(latitude_deg=results.latitude_deg, tracker=dict(axis_azimuth_deg=p.axis_azimuth_deg,
                                                                    max_rotation_deg=p.max_rotation_deg,
                                                                    backtracking=p.backtracking, gcr=f.gcr,
                                                                    pitch_m=f.pitch_m),
                    monthly_daily_kwh_m2=dict(reference=list(results.base_daily), tracker=list(results.tracker_daily)),
                    field=dict(modules_per_row=f.modules_per_row, modules_per_tracker=f.modules_per_tracker,
                               trackers_per_line=f.trackers_per_line, lines=f.lines, count=f.count, kwp=f.kwp),
                    days={day: [dict(hour=r.hour, ideal_deg=r.ideal_deg, applied_deg=r.applied_deg,
                                     backtracked=r.backtracked, limited=r.limited) for r in rotations]
                          for day, (_, rotations) in results.days.items()})

    def blockers(self, p, results):
        w = words()
        found = [w["blockers"]["wind"], w["blockers"]["shading_loads"]]
        if p.stow_angle_deg is None:
            found.append(w["blockers"]["stow"])
        if results.field.count == 0:
            found.append(w["blockers"]["empty"])
        return found

    def figures(self, p, results, directory):
        return figures.draw(results, words(), directory)
