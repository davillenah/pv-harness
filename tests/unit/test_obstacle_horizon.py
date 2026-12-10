import math
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

from pvharness.core import language
from pvharness.modules.shading import domain, figures
from pvharness.modules.shading.parameters import Obstacle


def obstacle(name, x, y, radius):
    return Obstacle(name, x, y, radius)


class ObstacleHorizonTest(unittest.TestCase):
    POSITIONS = [(-1.0, 0.0), (1.0, 0.0)]  # centre at the origin

    def test_azimuth_width_and_elevation_from_the_centre_of_the_modules(self):
        found = domain.obstacle_horizon([obstacle("mast", 0.0, 10.0, 1.0)], self.POSITIONS, 9.0)[0]
        self.assertAlmostEqual(found.azimuth_deg, 0.0)
        self.assertAlmostEqual(found.half_width_deg, math.degrees(math.asin(0.1)))
        self.assertAlmostEqual(found.elevation_deg, 45.0)  # 9 m over the 9 m to its face

    def test_azimuth_is_clockwise_from_north(self):
        east = domain.obstacle_horizon([obstacle("e", 10.0, 0.0, 0.5)], self.POSITIONS, 1.0)[0]
        west = domain.obstacle_horizon([obstacle("w", -10.0, 0.0, 0.5)], self.POSITIONS, 1.0)[0]
        self.assertAlmostEqual(east.azimuth_deg, 90.0)
        self.assertAlmostEqual(west.azimuth_deg, 270.0)

    def test_an_obstacle_over_the_centre_hides_the_whole_sky_around(self):
        found = domain.obstacle_horizon([obstacle("tree", 0.2, 0.0, 1.0)], self.POSITIONS, 3.0)[0]
        self.assertEqual((found.half_width_deg, found.elevation_deg), (90.0, 90.0))

    def test_the_polar_figure_is_drawn_in_both_languages(self):
        site = SimpleNamespace(latitude=-34.6, positions=tuple(self.POSITIONS))
        parameters = SimpleNamespace(obstacles=(obstacle("mast", 3.0, 8.0, 0.5),), design_height_m=4.0)
        text = {"june": "June", "equinox": "Equinox", "december": "December"}
        for code in ("es", "en"):
            with language.use(code), tempfile.TemporaryDirectory() as temp:
                path = figures.horizon_polar(parameters, site, text, Path(temp))
                self.assertTrue(Path(path).is_file())


if __name__ == "__main__":
    unittest.main()
