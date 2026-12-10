"""Koppen-Geiger classification (Peel et al. 2007, Table 1)."""
import unittest

from pvharness.core.errors import ParameterError
from pvharness.shared.climate import classify, indices

# invented monthly series, January first
TROPICAL_WET = ([27] * 12, [250] * 12)
DESERT = ([15, 17, 20, 24, 28, 32, 34, 33, 30, 25, 19, 15], [5, 4, 3, 2, 1, 0, 0, 0, 1, 2, 3, 5])
SOUTHERN_HUMID = ([24, 23, 21, 17, 14, 11, 10, 12, 14, 17, 20, 23], [100, 95, 110, 90, 80, 60, 65, 70, 75, 100, 95, 100])
MEDITERRANEAN = ([10, 11, 13, 15, 19, 23, 26, 26, 23, 19, 14, 11], [90, 80, 60, 40, 20, 5, 2, 4, 20, 60, 90, 100])
POLAR = ([-30, -28, -25, -18, -8, 0, 4, 3, -2, -12, -22, -28], [10] * 12)
SUBARCTIC = ([-40, -36, -25, -8, 5, 14, 17, 14, 5, -9, -28, -38], [10, 8, 8, 10, 20, 40, 50, 45, 30, 20, 15, 12])


class ClassifyTest(unittest.TestCase):
    def test_each_group_from_its_criteria(self):
        self.assertEqual(classify(*TROPICAL_WET).code, "Af")
        self.assertEqual(classify(*DESERT).code, "BWh")
        self.assertEqual(classify(*SOUTHERN_HUMID).code, "Cfa")
        self.assertEqual(classify(*MEDITERRANEAN).code, "Csa")
        self.assertEqual(classify(*POLAR).code, "ET")
        self.assertEqual(classify(*SUBARCTIC).code, "Dfd")  # Tcold < -38 and only three months above 10 C

    def test_summer_is_the_warmer_half_in_either_hemisphere(self):
        south = indices(*SOUTHERN_HUMID)
        self.assertEqual(south.pswet, 110)  # March lies in the southern summer half (ONDJFM)
        north = indices(*MEDITERRANEAN)
        self.assertEqual(north.psdry, 2)  # July lies in the northern summer half (AMJJAS)

    def test_the_arid_threshold_follows_the_season_of_the_rain(self):
        winter_rain = indices(*MEDITERRANEAN)  # more than 70 % of the rain in the cool half
        self.assertAlmostEqual(winter_rain.pthreshold, 2 * winter_rain.mat)
        even = indices(*SOUTHERN_HUMID)
        self.assertAlmostEqual(even.pthreshold, 2 * even.mat + 14)

    def test_twelve_months_are_required_and_rain_is_never_negative(self):
        with self.assertRaises(ParameterError):
            classify([20] * 11, [10] * 11)
        with self.assertRaises(ParameterError):
            classify([20] * 12, [-1] + [10] * 11)


if __name__ == "__main__":
    unittest.main()
