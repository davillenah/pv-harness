import unittest

import numpy as np

from pvharness.core.errors import ParameterError
from pvharness.modules.shading import domain, parameters
from tests.support import raw_inputs

MONTH = {"delta": 23.45, "ws": 74.0, "H": 2.5, "Hd": 1.0, "days": 30}
SITE = domain.Site(-35.0, 10, 28, 0.2, (MONTH,), 20, 23.0, 25.0)


class ShadingTest(unittest.TestCase):
    def setUp(self):
        self.p = parameters.parse(raw_inputs("shading"))

    def test_placed_modules_replace_the_even_spacing(self):
        placed = domain.Site(-35.0, 10, 28, 0.2, (MONTH,), 2, 23.0, 25.0, ((1.0, 2.0), (3.0, 4.0)))
        self.assertEqual(domain.module_positions(placed).tolist(), [[1.0, 2.0], [3.0, 4.0]])

    def test_row_is_perpendicular_to_the_azimuth(self):
        self.assertEqual(SITE.row_bearing, 118)

    def test_positions_are_centred_on_the_structure(self):
        positions = domain.module_positions(SITE)
        first, last = np.hypot(*positions[0]), np.hypot(*positions[-1])
        self.assertAlmostEqual(first + last, 25.0)

    def test_obstacle_towards_the_sun_shades(self):
        obstacle = (parameters.Obstacle("t", 0, 10, 2),)
        sun = np.array([0.0, 0.8, 0.6])
        here = np.array([[0.0, 0.0], [30.0, 0.0]])
        self.assertEqual(list(domain.shaded(here, sun, obstacle, 7)), [True, False])
        self.assertEqual(list(domain.shaded(here, sun, obstacle, 5)), [False, False])

    def test_obstacle_behind_the_sun_does_not_shade(self):
        sun = np.array([0.0, -0.8, 0.6])
        self.assertFalse(domain.shaded(np.array([[0.0, 0.0]]), sun, (parameters.Obstacle("t", 0, 10, 2),), 50).any())

    def test_taller_obstacles_never_lose_less(self):
        study = domain.run(self.p, SITE)
        losses = [study.heights[h].loss_pct for h in self.p.heights_m]
        self.assertEqual(losses, sorted(losses))
        self.assertTrue(0 < study.incidence_pct < 10)

    def test_clear_distance(self):
        self.assertAlmostEqual(domain.clear_distance(1, 45), 1.0)

    def test_estimated_heights_must_be_studied(self):
        raw = raw_inputs("shading")
        raw["estimated_heights_m"] = [3, 8]
        with self.assertRaises(ParameterError):
            parameters.parse(raw)


if __name__ == "__main__":
    unittest.main()
