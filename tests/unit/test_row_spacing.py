import math
import unittest

from pvharness.core.errors import ParameterError
from pvharness.core.parameters import ParameterReader
from pvharness.shared import row_spacing
from pvharness.shared.row_spacing import Spacing, pitch, shadow_reach


class RowSpacingTest(unittest.TestCase):
    def test_at_noon_the_shadow_follows_the_solar_altitude(self):
        altitude = 90 - 33 - 23.45
        self.assertAlmostEqual(shadow_reach(-33, 0, 0), 1 / math.tan(math.radians(altitude)), places=6)

    def test_both_hemispheres_mirror_each_other(self):
        self.assertAlmostEqual(shadow_reach(-33, 0, 2), shadow_reach(33, 180, -2), places=6)

    def test_a_longer_window_needs_rows_further_apart(self):
        near, far = (pitch(Spacing(no_shade_hours=h, latitude=-33, azimuth=0), 2.0, 30, 0.02) for h in (1, 3))
        self.assertGreater(far, near)

    def test_flat_modules_only_need_the_gap(self):
        self.assertAlmostEqual(pitch(Spacing(no_shade_hours=2, latitude=-33, azimuth=0), 2.0, 0, 0.02), 2.02)

    def test_a_given_pitch_may_not_overlap_rows(self):
        with self.assertRaisesRegex(ParameterError, "overlap"):
            pitch(Spacing(pitch_m=1.0), 2.0, 10, 0.02)

    def test_one_rule_only(self):
        for raw in ({}, dict(pitch_m=3, no_shade_hours=2)):
            with self.subTest(raw=raw), self.assertRaises(ParameterError):
                row_spacing.parse(ParameterReader(raw, "row_spacing"))

    def test_the_sun_must_be_up(self):
        with self.assertRaisesRegex(ParameterError, "below the horizon"):
            shadow_reach(62, 180, 6)


if __name__ == "__main__":
    unittest.main()
