"""Single-axis tracker geometry: the angles against hand-checked values and the field against the module size."""
import copy
import json
import math
import unittest
from dataclasses import replace

from pvharness.core import language
from pvharness.core.errors import ParameterError
from pvharness.modules.tracker_geometry import domain, parameters
from pvharness.modules.tracker_geometry.module import TrackerGeometryModule
from pvharness.shared import hourly, tracker as axis
from pvharness.shared.orientation import Landscape, Portrait
from tests.support import ROOT

INPUTS = ROOT / "examples" / "ground-tracker" / ".pvharness" / "inputs" / "tracker-geometry.json"
SIZE = domain.ModuleSize(2.0, 1.0, 500.0)


def raw(**changes):
    data = copy.deepcopy(json.loads(INPUTS.read_text(encoding="utf-8")))
    data.update(changes)
    return data


def tracking(gcr=0.35, backtracking=True, limit=60.0, axis=180.0):
    return domain.Tracking(axis, limit, backtracking, gcr)


class AngleTest(unittest.TestCase):
    def test_sun_at_noon_on_the_equator_at_equinox_needs_no_rotation(self):
        sun = domain.sun_position(0.0, 0.0, 0.0)
        self.assertAlmostEqual(sun.zenith_deg, 0.0, places=6)
        self.assertAlmostEqual(domain.ideal_rotation(sun, 180.0), 0.0, places=6)

    def test_sun_in_the_east_gives_minus_sixty_for_a_north_south_axis(self):
        # zenith 60 deg, azimuth 90 deg (east), axis azimuth 180 deg: R = atan(tan 60 * sin(-90)) = -60 deg
        self.assertAlmostEqual(domain.ideal_rotation(domain.Sun(60.0, 90.0), 180.0), -60.0, places=9)

    def test_sun_in_the_west_is_the_mirror(self):
        self.assertAlmostEqual(domain.ideal_rotation(domain.Sun(60.0, 270.0), 180.0), 60.0, places=9)

    def test_axis_azimuth_zero_flips_the_sign(self):
        self.assertAlmostEqual(domain.ideal_rotation(domain.Sun(60.0, 90.0), 0.0), 60.0, places=9)

    def test_morning_rotation_faces_east_and_afternoon_west_in_both_hemispheres(self):
        for latitude in (45.0, -33.0):
            morning = domain.rotation_at(latitude, 0.0, -3, tracking(backtracking=False))
            afternoon = domain.rotation_at(latitude, 0.0, 3, tracking(backtracking=False))
            self.assertLess(morning.ideal_deg, 0)
            self.assertAlmostEqual(morning.ideal_deg, -afternoon.ideal_deg, places=9)

    def test_sun_position_at_solar_noon_is_south_in_the_north_and_north_in_the_south(self):
        self.assertAlmostEqual(domain.sun_position(45.0, 0.0, 0.0).azimuth_deg, 180.0, places=6)
        self.assertAlmostEqual(domain.sun_position(-33.0, 0.0, 0.0).azimuth_deg, 0.0, places=6)

    def test_night_gives_no_rotation(self):
        self.assertIsNone(domain.rotation_at(45.0, -23.45, 11, tracking()))


class BacktrackingTest(unittest.TestCase):
    def test_it_applies_only_when_cos_is_below_gcr(self):
        angle, moved = domain.backtrack(60.0, 0.6)  # cos 60 = 0.5 < 0.6
        self.assertTrue(moved)
        self.assertAlmostEqual(angle, 60.0 - math.degrees(math.acos(0.5 / 0.6)))
        self.assertEqual(domain.backtrack(60.0, 0.4), (60.0, False))  # cos 60 = 0.5 >= 0.4

    def test_it_reduces_the_rotation_and_keeps_the_sign(self):
        angle, _ = domain.backtrack(-70.0, 0.5)
        self.assertGreater(angle, -70.0)
        self.assertLess(angle, 0.0)

    def test_at_the_threshold_the_rotation_goes_to_zero(self):
        angle, _ = domain.backtrack(60.0, 1.0)
        self.assertAlmostEqual(angle, 0.0, places=9)

    def test_the_limit_clips_the_applied_rotation(self):
        item = domain.rotation_at(0.0, 0.0, 5.5, tracking(backtracking=False, limit=45.0))
        self.assertTrue(item.limited)
        self.assertAlmostEqual(item.applied_deg, 45.0)


class FieldTest(unittest.TestCase):
    def setUp(self):
        self.p = parameters.parse(raw())

    def test_pitch_and_gcr_are_two_views_of_one_value(self):
        pitch, gcr = domain.pitch_and_gcr(1.0, gcr=0.4)
        self.assertAlmostEqual(pitch, 2.5)
        self.assertAlmostEqual(domain.pitch_and_gcr(1.0, pitch_m=2.5)[1], gcr)

    def test_rows_that_would_overlap_are_refused(self):
        with self.assertRaises(ParameterError):
            domain.pitch_and_gcr(2.0, pitch_m=1.5)
        with self.assertRaises(ParameterError):
            domain.pitch_and_gcr(2.0)

    def test_collector_width_follows_the_orientation_and_the_modules_across(self):
        self.assertAlmostEqual(domain.collector_width(SIZE, Portrait(), 1, 0.02), 2.0)
        self.assertAlmostEqual(domain.collector_width(SIZE, Landscape(), 2, 0.02), 2.02)

    def test_modules_per_row_keep_the_end_and_drive_clearances(self):
        n = domain.modules_per_row(SIZE, Portrait(), self.p)
        used = n * 1.0 + (n - 1) * self.p.module_gap_m + self.p.drive_gap_m + 2 * self.p.end_clearance_m
        self.assertLessEqual(used, self.p.tracker_length_m + 1e-9)
        self.assertGreater(used + 1.0 + self.p.module_gap_m, self.p.tracker_length_m)

    def test_field_count_and_power(self):
        placed = domain.field(SIZE, Portrait(), self.p)
        self.assertEqual(placed.count, placed.lines * placed.trackers_per_line * placed.modules_per_tracker)
        self.assertAlmostEqual(placed.kwp, placed.count * 0.5)
        self.assertGreaterEqual(placed.lines, 1)

    def test_a_smaller_gcr_gives_fewer_lines(self):
        wide = domain.field(SIZE, Portrait(), parameters.parse(raw(gcr=0.25)))
        tight = domain.field(SIZE, Portrait(), parameters.parse(raw(gcr=0.5)))
        self.assertLess(wide.lines, tight.lines)

    def test_land_narrower_than_the_collector_has_no_lines(self):
        self.assertEqual(domain.field(SIZE, Portrait(), parameters.parse(raw(available_width_m=1.5))).count, 0)


class ParameterTest(unittest.TestCase):
    def test_both_or_neither_of_gcr_and_pitch_are_refused(self):
        with self.assertRaises(ParameterError):
            parameters.parse(raw(row_pitch_m=6.0))
        data = raw()
        del data["gcr"]
        with self.assertRaises(ParameterError):
            parameters.parse(data)

    def test_ranges(self):
        for change in (dict(gcr=1.5), dict(max_rotation_deg=10), dict(orientation="diagonal"),
                       dict(backtracking="yes"), dict(modules_across=0), dict(hours=[20]), dict(axis_azimuth_deg=400)):
            with self.subTest(change), self.assertRaises(ParameterError):
                parameters.parse(raw(**change))

    def test_stow_is_optional(self):
        data = raw()
        del data["stow_angle_deg"]
        self.assertIsNone(parameters.parse(data).stow_angle_deg)


DAYS_IN_MONTH = (31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31)
MEAN_DAYS = (17, 47, 75, 105, 135, 162, 198, 228, 258, 288, 318, 344)


def months(latitude, h=5.0, hd=1.5):
    """Invented monthly irradiation with the declination and sunset angle each month needs."""
    found = []
    for number, days in zip(MEAN_DAYS, DAYS_IN_MONTH):
        delta = 23.45 * math.sin(math.radians(360 * (284 + number) / 365))
        sunset = math.degrees(math.acos(-math.tan(math.radians(latitude)) * math.tan(math.radians(delta))))
        found.append(dict(delta=delta, ws=sunset, H=h, Hd=hd, days=days))
    return found


class ModuleTest(unittest.TestCase):
    requirements = {"site.latitude": -33.0, "pv_module.length": 2.0, "pv_module.width": 1.0, "pv_module.power": 500,
                    "solar.monthly": months(-33.0), "array.tilt": 0.0, "array.azimuth": 180.0, "array.albedo": 0.2}

    def run_module(self, **changes):
        module = TrackerGeometryModule()
        p = module.parse(raw(**changes))
        return module, p, module.compute(p, self.requirements)

    def test_outputs_and_both_languages_have_no_unresolved_markers(self):
        module, p, results = self.run_module()
        names = {o.name for o in module.outputs(p, results)}
        self.assertIn("tracker.pitch", names)
        for code in ("es", "en"):
            with language.use(code):
                markers = module.markers(p, results)
            self.assertNotIn("@@", "".join(markers.values()))
            self.assertTrue(markers["ROWS_ROTATION"])

    def test_noon_is_written_as_zero_and_not_minus_zero(self):
        module, p, results = self.run_module()
        with language.use("en"):
            rows = module.markers(p, results)["ROWS_ROTATION"]
        self.assertNotIn("-0.0", rows)

    def test_pitch_given_instead_of_gcr(self):
        data = raw(row_pitch_m=5.0)
        del data["gcr"]
        module = TrackerGeometryModule()
        results = module.compute(module.parse(data), self.requirements)
        self.assertAlmostEqual(results.field.gcr, 2.0 / 5.0)

    def test_open_matters_include_wind_and_missing_stow(self):
        data = raw()
        del data["stow_angle_deg"]
        module = TrackerGeometryModule()
        p = module.parse(data)
        with language.use("en"):
            found = module.blockers(p, module.compute(p, self.requirements))
        self.assertTrue(any("stow" in text for text in found))
        self.assertTrue(any("wind" in text for text in found))

    def test_a_backtracking_tracker_never_rotates_more_than_the_ideal_one(self):
        _, _, results = self.run_module()
        for rotations in (r for _, r in results.days.values()):
            for item in rotations:
                self.assertLessEqual(abs(item.applied_deg), abs(item.ideal_deg) + 1e-9)

    def test_design_days_follow_the_hemisphere(self):
        self.assertAlmostEqual(domain.day_declination("winter", -33.0), 23.45)
        self.assertAlmostEqual(domain.day_declination("winter", 45.0), -23.45)


if __name__ == "__main__":
    unittest.main()


class GeneralAxisTest(unittest.TestCase):
    def test_axis_tilt_at_zenith_sun_gives_zero_rotation_and_the_axis_tilt_as_surface_tilt(self):
        sun = domain.Sun(0.0, 0.0)
        self.assertAlmostEqual(domain.ideal_rotation(sun, 180.0, 10.0), 0.0, places=9)
        self.assertAlmostEqual(float(axis.surface_tilt(0.0, 10.0)), 10.0, places=9)

    def test_backtracking_on_flat_ground_matches_the_hand_value(self):
        angle, moved = domain.backtrack(-80.0, 0.4)
        self.assertTrue(moved)
        self.assertAlmostEqual(angle, -80.0 + math.degrees(math.acos(2.5 * math.cos(math.radians(80)))), places=9)
        self.assertAlmostEqual(angle, -15.73, places=1)

    def test_cross_axis_slope_changes_the_backtracking(self):
        flat, _ = domain.backtrack(-70.0, 0.4)
        sloped, _ = domain.backtrack(-70.0, 0.4, 10.0)
        self.assertNotAlmostEqual(flat, sloped)

    def test_shaded_fraction_without_backtracking(self):
        self.assertAlmostEqual(float(axis.shaded_fraction(70.0, 70.0, 0.4)), 1 - math.cos(math.radians(70)) / 0.4)
        self.assertAlmostEqual(float(axis.shaded_fraction(70.0, 70.0, 0.4)), 0.145, places=3)
        self.assertEqual(float(axis.shaded_fraction(60.0, 60.0, 0.4)), 0.0)

    def test_backtracking_removes_the_shade(self):
        ideal = 70.0
        angle, _ = axis.backtrack(ideal, 0.4)
        self.assertAlmostEqual(float(axis.shaded_fraction(ideal, angle, 0.4)), 0.0, places=9)

    def test_normal_faces_west_for_a_positive_rotation_on_a_north_south_axis(self):
        east, north, up = axis.normal(30.0, 180.0, 0.0)
        self.assertAlmostEqual(float(east), -0.5, places=9)
        self.assertAlmostEqual(float(north), 0.0, places=9)
        self.assertAlmostEqual(float(up), math.cos(math.radians(30)), places=9)

    def test_a_still_orientation_gives_the_irradiation_of_the_fixed_plane(self):
        month = months(-33.0)[0]
        plane = hourly.Plane(-33.0, 30.0, 0.0, 0.2)
        normal = (0.0, math.sin(math.radians(30)), math.cos(math.radians(30)))  # tilted 30 degrees toward the north
        still = hourly.daily_irradiation(month, plane, lambda east, north, up: (0 * east, normal[1] + 0 * east, normal[2] + 0 * east))
        self.assertAlmostEqual(still, hourly.daily_irradiation(month, plane), places=9)

    def test_a_tracker_receives_more_than_a_flat_plane_and_publishes_the_ratio(self):
        module = TrackerGeometryModule()
        p = module.parse(raw())
        results = module.compute(p, ModuleTest.requirements)
        outputs = {o.name: o.value for o in module.outputs(p, results)}
        self.assertLess(outputs["planes.loss"], 0)
        self.assertTrue(all(ratio > 1 for ratio in outputs["planes.monthly_ratio"]))

    def test_wind_speeds_are_reported_as_data_not_as_a_check(self):
        module = TrackerGeometryModule()
        p = module.parse(raw(design_wind_speed_m_s=40, stow_rated_wind_speed_m_s=35))
        with language.use("en"):
            text = module.markers(p, module.compute(p, ModuleTest.requirements))["WIND_CLAUSE"]
        self.assertIn("exceeds", text)
        self.assertIn("40", text)

    def test_tilted_axis_and_slope_parameters_have_ranges(self):
        for change in (dict(axis_tilt_deg=40), dict(cross_axis_slope_deg=25), dict(design_wind_speed_m_s=-1)):
            with self.subTest(change), self.assertRaises(ParameterError):
                parameters.parse(raw(**change))

    def test_the_figure_is_drawn(self):
        import tempfile
        from pathlib import Path
        module = TrackerGeometryModule()
        p = module.parse(raw())
        with tempfile.TemporaryDirectory() as folder, language.use("en"):
            paths = module.figures(p, module.compute(p, ModuleTest.requirements), Path(folder))
            self.assertTrue(paths[0].is_file())


class FollowingModulesTest(unittest.TestCase):
    def test_the_record_a_tracker_publishes_rebuilds_the_same_motion(self):
        module = TrackerGeometryModule()
        p = module.parse(raw())
        results = module.compute(p, ModuleTest.requirements)
        record = {o.name: o.value for o in module.outputs(p, results)}["tracker.tracking"]
        month = ModuleTest.requirements["solar.monthly"][5]
        plane = hourly.Plane(-33.0, 0.0, 180.0, 0.2, axis.orientation_from(record))
        self.assertAlmostEqual(hourly.daily_irradiation(month, plane), results.tracker_daily[5], places=9)

    def test_a_plane_that_moves_changes_the_inverter_study_input(self):
        from pvharness.modules.electrical_design.inverter.module import gather
        module = TrackerGeometryModule()
        p = module.parse(raw())
        results = module.compute(p, ModuleTest.requirements)
        published = {o.name: o.value for o in module.outputs(p, results)}
        self.assertIn("layout.module_count", published)
        self.assertIn("layout.dc_power", published)

    def test_field_power_matches_the_module_count(self):
        module = TrackerGeometryModule()
        p = module.parse(raw())
        published = {o.name: o.value for o in module.outputs(p, module.compute(p, ModuleTest.requirements))}
        self.assertAlmostEqual(published["layout.dc_power"], published["layout.module_count"] * 0.5)


class StowDirectionTest(unittest.TestCase):
    """The side a stowed tracker faces is data of the project: declared, never assumed nor deduced."""

    def test_it_is_not_declared_by_default_and_nothing_is_assumed(self):
        self.assertIsNone(parameters.parse(raw()).stow_direction)
        self.assertIsNone(parameters.parse(raw(stow_direction=None)).stow_direction)

    def test_east_and_west_are_accepted_as_declared(self):
        for side in ("east", "west"):
            self.assertEqual(parameters.parse(raw(stow_direction=side)).stow_direction, side)

    def test_the_same_angle_with_either_side_is_two_declarations(self):
        self.assertNotEqual(parameters.parse(raw(stow_direction="east")).stow_direction,
                            parameters.parse(raw(stow_direction="west")).stow_direction)

    def test_other_values_are_refused(self):
        for value in ("north", "South", "", 1, True):
            with self.subTest(value=value), self.assertRaises(ParameterError):
                parameters.parse(raw(stow_direction=value))

    def test_a_direction_without_its_angle_is_refused(self):
        data = raw(stow_direction="east")
        del data["stow_angle_deg"]
        with self.assertRaisesRegex(ParameterError, "stow_angle_deg"):
            parameters.parse(data)

    def test_an_east_west_axis_has_no_east_or_west_side(self):
        for azimuth in (90, 270):
            with self.subTest(azimuth=azimuth), self.assertRaisesRegex(ParameterError, "east-west"):
                parameters.parse(raw(stow_direction="east", axis_azimuth_deg=azimuth))
        self.assertIsNone(parameters.parse(raw(axis_azimuth_deg=90)).stow_direction)

    def test_declaring_it_does_not_publish_geometry_yet(self):
        # the placements need more than the side (where the drive stands along a tracker); nothing is published without it
        def names(**changes):
            module, p, results = ModuleTest().run_module(**changes)
            return [o.name for o in module.outputs(p, results)]
        self.assertEqual(names(), names(stow_direction="east"))
        self.assertNotIn("layout.placements", names(stow_direction="east"))
        self.assertNotIn("layout.high_edge_rise", names(stow_direction="west"))

    def test_the_input_schema_knows_the_property(self):
        schema = json.loads((ROOT / "schemas" / "inputs" / "tracker-geometry.schema.json").read_text(encoding="utf-8"))
        self.assertEqual(schema["properties"]["stow_direction"]["enum"], ["east", "west"])
