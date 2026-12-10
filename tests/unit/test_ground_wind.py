import json
import math
import unittest
from pathlib import Path
from types import SimpleNamespace

from pvharness.core.errors import ParameterError
from pvharness.modules.ground_wind import domain, parameters
from pvharness.shared import velocity_pressure

GEOMETRY = domain.Geometry(tilt_deg=30, chord_m=1.9, mean_height_m=1.075, row_spacing_m=3.265, row_length_m=59.0,
                           rows=4, gap_m=0.02, opening_m=0.1, blockage_pct=3)
EXAMPLE = Path(__file__).resolve().parents[2] / "examples" / "ground-mounted" / ".pvharness" / "inputs" / "ground-wind.json"
CLIMATE = SimpleNamespace(speed_m_s=45.0, exposure="C", kzt=1.0, kd=0.85, altitude_m=0)


class VelocityPressureTest(unittest.TestCase):
    def test_kz_follows_table_1_13_1(self):
        for exposure, height, printed in (("B", 5, 0.59), ("C", 10, 1.0), ("D", 30, 1.44), ("C", 2, 0.87)):
            self.assertAlmostEqual(velocity_pressure.exposure_coefficient(exposure, height), printed, delta=0.006)

    def test_qh_is_equation_1_13_1(self):
        self.assertAlmostEqual(velocity_pressure.velocity_pressure(40, 1.0, 1.0, 0.85, 1.0), 0.613 * 0.85 * 1600)
        self.assertAlmostEqual(velocity_pressure.elevation_factor(600), 0.93, delta=0.002)


class CoefficientsTest(unittest.TestCase):
    def test_static_lines_on_a_log_area_axis(self):
        self.assertAlmostEqual(domain.static("GCgn", 2, 30, 1), 5.0)
        self.assertAlmostEqual(domain.static("GCgn", 2, 30, 500), 1.5)
        self.assertAlmostEqual(domain.static("GCgn", 1, 30, 0.5), 3.0)
        middle = 10 ** ((math.log10(1) + math.log10(500)) / 2)
        self.assertAlmostEqual(domain.static("GCgn", 1, 30, middle), 2.0)

    def test_static_interpolates_the_tilt_between_5_and_15(self):
        self.assertAlmostEqual(domain.static("GCgn", 1, 10, 1), (1.5 + 3.0) / 2)

    def test_dynamic_follows_ns_area_and_damping(self):
        self.assertAlmostEqual(domain.dynamic("GCgn", 2, 30, 1, 0.1, 1.9, 1.0), 4.2)
        self.assertAlmostEqual(domain.dynamic("GCgn", 2, 30, 1, 0.5, 1.9, 1.0), 1.6 + (0.4 - 1.6) * 0.5)
        self.assertAlmostEqual(domain.dynamic("GCgn", 2, 30, 200, 1.5, 1.9, 1.0), 0.4)
        self.assertAlmostEqual(domain.damping_factor(0.04), 0.5)
        a1, a2 = domain.reference_areas(1.9)
        self.assertAlmostEqual(a1, 4 * 1.9 ** 2)
        between = domain.dynamic("GCgn", 2, 30, (a1 + a2) / 2, 0.1, 1.9, 1.0)
        self.assertAlmostEqual(between, (4.2 + 3.4) / 2)


class StudyTest(unittest.TestCase):
    def test_limits_zones_forces_and_combinations(self):
        loads = SimpleNamespace(dead_kpa=0.2, snow_kpa=1.0)
        study = domain.run(CLIMATE, GEOMETRY, SimpleNamespace(frequency_hz=2.4, damping=0.01), loads, (("module", 2.0),))
        self.assertTrue(study.inside)
        self.assertFalse(study.interior)  # four rows: every row is perimeter
        e = study.elements[0]
        self.assertAlmostEqual(e.fn_kn[2], study.qh_pa * sum(e.gcn[2]) * 2.0 / 1000)
        self.assertAlmostEqual(e.mc_knm[2], study.qh_pa * sum(e.gcm[2]) * 2.0 * 1.9 / 1000)
        wind = study.qh_pa * sum(e.gcn[2]) / 1000
        c = math.cos(math.radians(30))
        self.assertAlmostEqual(e.combinations_kpa["1"][0], 1.2 * 0.2 * c + 1.6 * c * c + 0.5 * wind)
        self.assertAlmostEqual(e.combinations_kpa["3"][1], 0.9 * 0.2 * c - wind)

    def test_out_of_scope_geometry_is_flagged(self):
        flat = domain.Geometry(**dict(vars(GEOMETRY), rows=2, mean_height_m=3.0))
        failed = {l.key for l in domain.limits(flat) if not l.ok}
        self.assertEqual(failed, {"rows", "height"})


class ParametersTest(unittest.TestCase):
    RAW = {"climate": {"basic_speed_m_s": 45, "exposure": "C", "topographic_factor": 1, "directionality_factor": 0.85,
                       "ground_altitude_m": 100, "source": "map"},
           "structure": {"lower_edge_height_m": 0.6, "support_spacing_m": 2.5, "dead_load_kpa": 0.08, "damping_ratio": 0.01,
                         "panel_gap_m": 0.02, "row_opening_m": 0.1, "support_blockage_pct": 3, "source": "drawings"}}

    def test_parses_and_requires_sources_and_a_known_exposure(self):
        self.assertEqual(parameters.parse(self.RAW).climate.exposure, "C")
        for section, key, value in (("climate", "source", " "), ("climate", "exposure", "A"), ("structure", "source", "")):
            raw = {k: dict(v) for k, v in self.RAW.items()}
            raw[section][key] = value
            with self.assertRaises(ParameterError):
                parameters.parse(raw)


if __name__ == "__main__":
    unittest.main()


class AbsentUnlessTest(unittest.TestCase):
    def test_an_absent_text_gives_way_to_the_module_that_covers_it(self):
        import tempfile
        from pathlib import Path
        from pvharness.core import documents
        with tempfile.TemporaryDirectory() as folder:
            build = Path(folder)
            entry = {"text": "not calculated", "unless": ["ground-wind"]}
            self.assertEqual(documents._absent_text(entry, build), "not calculated")
            (build / "ground-wind").mkdir()
            (build / "ground-wind" / documents.MARKERS_FILE).write_text("{}", encoding="utf-8")
            self.assertEqual(documents._absent_text(entry, build), "")
            self.assertEqual(documents._absent_text("plain", build), "plain")


class ProfileAndClampTest(unittest.TestCase):
    def test_simple_span_bending_shear_and_deflection(self):
        profile = parameters.Profile("C", 8.5, 3.2, 34.0, 250, 200000, 1.0, 200, 2, "catalogue")
        c = domain.profile_check(profile, 2.5, 1.9, 2.0, 1.0)
        w = 2.0 * 0.95
        self.assertAlmostEqual(c.moment_knm, w * 2.5 ** 2 / 8)
        self.assertAlmostEqual(c.shear_kn, w * 2.5 / 2)
        self.assertAlmostEqual(c.moment_rd_knm, 8.5e-6 * 250e3)
        self.assertAlmostEqual(c.shear_rd_kn, 3.2e-4 * 250e3 / math.sqrt(3))
        self.assertAlmostEqual(c.deflection_mm, 5 * 0.95 * 2.5 ** 4 / (384 * 2e8 * 34e-8) * 1000)
        self.assertAlmostEqual(c.deflection_limit_mm, 12.5)

    def test_service_pressure_and_clamp_tension(self):
        c = math.cos(math.radians(30))
        self.assertAlmostEqual(domain.service_pressure(0.2, 1.0, 1.5, 30), 0.2 * c + 1.5)
        self.assertAlmostEqual(domain.clamp_tension(2.0, 3.0, 4), 1.5)


class SolarMemoWindSpeedTest(unittest.TestCase):
    """FV-MC-01 quotes the basic wind speed from the wind module that ran (CHG-225)."""

    def _speed(self, ran):
        import tempfile
        from pathlib import Path
        from pvharness.core import documents
        import dataclasses
        memo = next(d for d in documents.discover() if d.id == "memo-01-solar")
        memo = dataclasses.replace(memo, parts=tuple(p for p in memo.parts if p.prefix in ("WA_", "GW_")))
        with tempfile.TemporaryDirectory() as folder:
            build = Path(folder)
            for module, markers in ran.items():
                (build / module).mkdir()
                documents.keep_markers(build / module, markers)
            found = documents.markers(memo, build, "es")
        return found["WA_BASIC_SPEED"] + found["GW_BASIC_SPEED"]

    def test_the_ground_wind_speed_is_quoted_for_a_ground_mounted_array(self):
        self.assertEqual(self._speed({"ground-wind": {"BASIC_SPEED": "45,0"}}), "45,0")

    def test_the_roof_wind_speed_is_quoted_when_wind_action_ran(self):
        self.assertEqual(self._speed({"wind-action": {"BASIC_SPEED": "39,0"}}), "39,0")

    def test_a_dash_when_no_wind_module_ran(self):
        self.assertEqual(self._speed({}), "–")


class FoundationActionsTest(unittest.TestCase):
    """CHG-225: the support actions reach each foundation and its tests."""

    SUPPORT = domain.SupportActions(vertical_kn=30.0, horizontal_kn=18.0, uplift_kn=35.0, moment_knm=10.0)

    def test_one_post_takes_the_whole_support(self):
        f = domain.foundation_actions(self.SUPPORT, 1)
        self.assertEqual((f.tension_kn, f.lateral_kn), (35.0, 18.0))

    def test_two_posts_share_the_action_and_take_the_moment_as_a_couple(self):
        f = domain.foundation_actions(self.SUPPORT, 2, 2.0)
        self.assertAlmostEqual(f.tension_kn, 35.0 / 2 + 10.0 / 2.0)
        self.assertAlmostEqual(f.lateral_kn, 9.0)

    def test_a_pressed_support_gives_no_tension_without_moment(self):
        pressed = domain.SupportActions(30.0, 18.0, -5.0, 0.0)
        self.assertEqual(domain.foundation_actions(pressed, 1).tension_kn, 0.0)

    def test_each_zone_is_compared_with_its_tests(self):
        zones = [{"name": "A", "tension": {"test_kn": 30}, "lateral": {"test_kn": 5}},
                 {"name": "B", "tension": {"test_kn": None}, "lateral": {"test_kn": 20}}]
        found = domain.zone_checks(domain.FoundationActions(22.5, 9.0), zones)
        self.assertEqual((found[0]["tension_ok"], found[0]["lateral_ok"]), (True, False))
        self.assertEqual((found[1]["tension_ok"], found[1]["lateral_ok"]), (None, True))

    def test_two_posts_need_their_spacing(self):
        from pvharness.core.errors import ParameterError
        raw = json.loads(EXAMPLE.read_text(encoding="utf-8"))
        del raw["foundations"]["post_spacing_m"]
        with self.assertRaises(ParameterError):
            parameters.parse(raw)
        raw["foundations"]["per_support"] = 1
        self.assertIsNone(parameters.parse(raw).foundations.post_spacing_m)
