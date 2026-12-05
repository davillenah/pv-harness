import math
import unittest

from pvharness.shared import hourly
from pvharness.shared.row_shading import annual_loss_pct, shaded_fraction

MONTH = dict(delta=0.0, ws=90.0, H=5.0, Hd=1.5, days=30)
PLANE = hourly.Plane(-33.0, 30.0, 0.0, 0.2)


def sun(altitude_deg):
    return math.sin(math.radians(altitude_deg)), math.cos(math.radians(altitude_deg))


class ShadedFractionTest(unittest.TestCase):
    def test_vertical_rows_follow_the_shadow_length(self):
        up, facing = sun(45)
        self.assertAlmostEqual(float(shaded_fraction(up, facing, 2.0, 90, 1.0)), 0.5)

    def test_a_high_sun_clears_the_next_row(self):
        self.assertEqual(float(shaded_fraction(*sun(80), 2.0, 30, 5.0)), 0.0)

    def test_a_sun_on_the_horizon_shades_the_whole_row(self):
        self.assertAlmostEqual(float(shaded_fraction(*sun(0.0001), 2.0, 30, 5.0)), 1.0, places=3)

    def test_with_the_sun_behind_no_face_is_shaded(self):
        self.assertEqual(float(shaded_fraction(0.5, -0.8, 2.0, 30, 2.0)), 0.0)


class AnnualLossTest(unittest.TestCase):
    def loss(self, pitch, rows=4):
        return annual_loss_pct([MONTH], PLANE, 2.0, pitch, rows)

    def test_closer_rows_lose_more(self):
        self.assertGreater(self.loss(2.0), self.loss(4.0))

    def test_one_row_loses_nothing(self):
        self.assertEqual(self.loss(2.0, rows=1), 0.0)

    def test_the_front_row_is_not_counted(self):
        self.assertAlmostEqual(self.loss(2.0, 2) / self.loss(2.0, 4), (1 / 2) / (3 / 4))


if __name__ == "__main__":
    unittest.main()
