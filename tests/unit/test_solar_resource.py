import unittest

from pvharness.core.errors import ParameterError
from pvharness.modules.solar_resource import domain, parameters
from pvharness.modules.solar_resource.parameters import Plane
from pvharness.modules.solar_resource.presenter import compass_point, degrees_minutes_seconds, signed
from pvharness.core.services import CachedSource, OfflineTransport
from pvharness.modules.solar_resource.module import SolarResourceModule
from tests.support import REFERENCE_PROJECT, raw_inputs


class _Services:
    source = CachedSource(REFERENCE_PROJECT / ".pvharness" / "cache", OfflineTransport())


def acquired():
    return SolarResourceModule().acquire(parameters.parse(raw_inputs("solar-resource")), _Services())


def site(latitude=-35.0):
    p = acquired()
    return p, domain.SiteModel(latitude, p.solar_constant_kw, p.method.mean_day_numbers, p.method.days_per_month,
                               p.method.min_cos_zenith)


class SolarGeometryTest(unittest.TestCase):
    def test_declination_extremes(self):
        self.assertAlmostEqual(domain.declination(172), 23.45, places=1)
        self.assertAlmostEqual(domain.declination(355), -23.45, places=1)

    def test_equator_sunset_is_ninety_degrees(self):
        self.assertAlmostEqual(domain.sunset_angle(0, 15), 90.0)

    def test_horizontal_plane_recovers_global_irradiation(self):
        p, model = site()
        for month in range(12):
            basics = model.month_basics(month, p.ghi)
            total = model.irradiation(basics, Plane(0, 0, 0.2), 721).total
            self.assertAlmostEqual(total / basics.ghi, 1.0, delta=0.02)

    def test_numeric_model_matches_closed_form_facing_equator(self):
        p, model = site()
        # two different methods: a few percent in a single month is expected, the mean must be tighter
        deviations = [abs(r.plane.total / r.plane_closed_total - 1) for r in model.monthly(p.ghi, Plane(10, 0, 0.2), 721)]
        self.assertLess(max(deviations), 0.03)
        self.assertLess(sum(deviations) / 12, 0.015)

    def test_components_add_up(self):
        p, model = site()
        plane = model.irradiation(model.month_basics(0, p.ghi), Plane(30, 28, 0.2), 241)
        self.assertAlmostEqual(plane.total, plane.beam + plane.sky + plane.ground)

    def test_north_beats_south_in_the_southern_hemisphere(self):
        p, model = site()
        self.assertGreater(model.annual(p.ghi, Plane(30, 0, 0.2), 241), model.annual(p.ghi, Plane(30, 180, 0.2), 241))


class SolarParametersTest(unittest.TestCase):
    def assert_rejected(self, change):
        raw = raw_inputs("solar-resource")
        change(raw)
        with self.assertRaises(ParameterError):
            parameters.parse(raw)

    def test_tilt_out_of_range(self):
        self.assert_rejected(lambda r: r["array"].update(tilt=95))

    def test_incomplete_year(self):
        self.assert_rejected(lambda r: r["meteo"].update(ghi_nasa=[1.0] * 11))

    def test_external_series_are_acquired_for_the_adopted_plane(self):
        p = acquired()
        self.assertEqual((len(p.ghi), len(p.poa_pvgis)), (12, 12))
        self.assertEqual((p.meteo["period_start"], p.meteo["period_end"]), (2005, 2020))

    def test_azimuth_sweep_needs_zero(self):
        self.assert_rejected(lambda r: r["method"].update(azimuth_sweep=[15, 30]))

    def test_sweeps_include_the_adopted_plane(self):
        p = parameters.parse(raw_inputs("solar-resource"))
        self.assertIn(p.tilt_key, p.tilt_sweep)
        self.assertIn(p.azimuth_key, p.azimuth_sweep)


class SolarPresenterHelpersTest(unittest.TestCase):
    def test_degrees_minutes_seconds(self):
        self.assertEqual(degrees_minutes_seconds(-34.5, "N", "S"), "34°30'00\" S")

    def test_compass_and_sign(self):
        names = [str(i) for i in range(16)]
        self.assertEqual(compass_point(359, names), "0")
        self.assertEqual(signed(-1.26), "-1,3")
        self.assertEqual(signed(0), "+0,0")


if __name__ == "__main__":
    unittest.main()
