import math
import unittest

import numpy as np

from pvharness.shared import solar_geometry as sg


class SolarGeometryTest(unittest.TestCase):
    def test_the_declination_follows_the_year(self):
        self.assertAlmostEqual(sg.declination(172), 23.45, delta=0.05)  # near the June solstice
        self.assertAlmostEqual(sg.declination(355), -23.45, delta=0.05)  # near the December solstice
        self.assertAlmostEqual(sg.declination(81), 0.0, delta=0.5)  # near the equinox

    def test_the_components_are_a_unit_vector(self):
        east, north, up = sg.sun_components(-12.0, -10.0, 37.5)
        self.assertAlmostEqual(east ** 2 + north ** 2 + up ** 2, 1.0)

    def test_at_noon_on_the_equator_at_the_equinox_the_sun_is_overhead(self):
        east, north, up = sg.sun_components(0.0, 0.0, 0.0)
        self.assertAlmostEqual(up, 1.0)
        self.assertAlmostEqual(east, 0.0)
        self.assertAlmostEqual(north, 0.0)

    def test_the_morning_sun_is_in_the_east_and_the_afternoon_sun_in_the_west(self):
        self.assertGreater(sg.sun_components(10.0, 0.0, -30.0)[0], 0.0)
        self.assertLess(sg.sun_components(10.0, 0.0, 30.0)[0], 0.0)

    def test_an_array_of_hour_angles_gives_the_same_values_as_numbers(self):
        angles = np.array([-60.0, 0.0, 45.0])
        east, north, up = sg.sun_components(33.0, 12.0, angles)
        for index, angle in enumerate(angles):
            self.assertAlmostEqual(east[index], sg.sun_components(33.0, 12.0, angle)[0])
            self.assertAlmostEqual(up[index], sg.sun_components(33.0, 12.0, float(angle))[2])
        self.assertTrue(math.isfinite(float(north[0])))


class NoCopyTest(unittest.TestCase):
    def test_no_module_keeps_its_own_sun_direction_formula(self):
        from tests.support import ROOT
        shared = ROOT / "src" / "pvharness" / "shared" / "solar_geometry.py"
        for path in (ROOT / "src" / "pvharness").rglob("*.py"):
            if path != shared:
                self.assertNotIn("math.cos(phi) * math.cos(delta)", path.read_text(encoding="utf-8"), str(path))


if __name__ == "__main__":
    unittest.main()
