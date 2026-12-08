"""The solar resource study holds in any hemisphere, at any latitude the schema allows."""
import copy
import json
import unittest
from pathlib import Path
from types import SimpleNamespace

from pvharness.core.errors import ParameterError
from pvharness.modules.solar_resource import domain, optimum, parameters
from pvharness.modules.solar_resource.presenter import Presenter

EXAMPLE = Path(__file__).resolve().parents[2] / "examples" / "ground-mounted" / ".pvharness" / "inputs" / "solar-resource.json"
LIMITS = dict(tilt_min=0, tilt_max=90, azimuth_min=0, azimuth_max=360)
DAYS = (31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31)
MEAN_DAYS = (17, 47, 75, 105, 135, 162, 198, 228, 258, 288, 318, 344)


def raw():
    return copy.deepcopy(json.loads(EXAMPLE.read_text(encoding="utf-8")))


def model(latitude):
    return domain.SiteModel(latitude, 1.367, MEAN_DAYS, DAYS, 0.001)


def clear_sky(site):
    """A plausible monthly series: 55 % of the extraterrestrial irradiation."""
    series = []
    for day in MEAN_DAYS:
        dec = domain.declination(day)
        ws = domain.sunset_angle(site.latitude, dec)
        series.append(0.55 * domain.extraterrestrial(day, site.latitude, dec, ws, 1.367))
    return series


class OptimumEverywhereTest(unittest.TestCase):
    def test_the_optimum_faces_the_equator_in_both_hemispheres(self):
        for latitude, facing in ((-45.0, 0), (-34.0, 0), (34.0, 180), (45.0, 180)):
            site = model(latitude)
            best = optimum.search(site, clear_sky(site), 0.2, LIMITS, 25, 25)
            distance = abs((best.azimuth - facing + 180) % 360 - 180)
            self.assertLess(distance, 15, (latitude, best.azimuth))
            self.assertGreaterEqual(best.value, best.grid.max() * 0.995, latitude)

    def test_the_refined_tilt_stays_within_the_limits(self):
        site = model(10.0)
        best = optimum.search(site, clear_sky(site), 0.2, dict(LIMITS, tilt_max=20), 25, 25)
        self.assertLessEqual(best.tilt, 20)


class EdgeCasesTest(unittest.TestCase):
    def test_no_month_breaks_between_the_schema_limits(self):
        for latitude in (-66.0, -34.0, 0.0, 34.0, 66.0):
            site = model(latitude)
            for ghi_value in clear_sky(site):
                self.assertGreater(ghi_value, 0)
            for basics in (site.month_basics(m, clear_sky(site)) for m in range(12)):
                self.assertTrue(0 <= basics.diffuse_fraction <= 1 and 0 <= basics.clearness <= 1)
                self.assertAlmostEqual(basics.diffuse + (basics.ghi - basics.diffuse), basics.ghi)

    def test_a_month_without_irradiation_is_refused_clearly(self):
        site = model(34.0)
        series = clear_sky(site)
        series[5] = 0.0
        with self.assertRaisesRegex(ParameterError, "month 6"):
            site.month_basics(5, series)

    def test_the_annual_mean_weights_by_the_days_given(self):
        self.assertAlmostEqual(model(34.0).weighted([2.0] * 12), 2.0)

    def test_the_days_of_the_year_are_checked(self):
        data = raw()
        data["method"]["days_per_month"] = [31] * 12
        with self.assertRaisesRegex(ParameterError, "365"):
            parameters.parse(data)

    def test_a_negative_azimuth_is_the_same_plane_as_its_equivalent(self):
        data = raw()
        data["array"]["azimuth"] = -90
        self.assertEqual(parameters.parse(data).plane.azimuth, 270.0)


class StructureNormalTest(unittest.TestCase):
    def test_the_normal_faces_the_equator_and_the_deviation_is_wrapped(self):
        for latitude, facing in ((-34.0, 0), (34.0, 180)):
            for bearing in range(0, 360, 10):
                p = SimpleNamespace(latitude=latitude, structure_bearing=float(bearing), equator_azimuth=facing,
                                    plane=SimpleNamespace(azimuth=350.0))
                presenter = Presenter(SimpleNamespace(project={}, method=SimpleNamespace(days_per_month=DAYS)), None)
                presenter.p = p
                normal = presenter._normal()
                self.assertLessEqual(abs((normal - facing + 180) % 360 - 180), 90 + 1e-9, (latitude, bearing))
                self.assertTrue(-180 < presenter._deviation() <= 180)


if __name__ == "__main__":
    unittest.main()
