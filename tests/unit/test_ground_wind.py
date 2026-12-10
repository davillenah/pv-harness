import math
import unittest
from types import SimpleNamespace

from pvharness.core.errors import ParameterError
from pvharness.modules.ground_wind import domain, parameters
from pvharness.shared import velocity_pressure

GEOMETRY = domain.Geometry(tilt_deg=30, chord_m=1.9, mean_height_m=1.075, row_spacing_m=3.265, row_length_m=59.0,
                           rows=4, gap_m=0.02, opening_m=0.1, blockage_pct=3)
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
