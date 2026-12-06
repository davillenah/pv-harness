import unittest

from pvharness.modules.array_layout import figures

MODULE = dict(east_m=10.0, north_m=5.0, size_along_m=2.0, size_across_m=1.0)


class AreaPlanTest(unittest.TestCase):
    def test_rows_running_east_lie_along_the_east_axis(self):
        found = figures.corners(MODULE, 90)
        self.assertAlmostEqual(max(e for e, _ in found) - min(e for e, _ in found), 2.0)
        self.assertAlmostEqual(max(n for _, n in found) - min(n for _, n in found), 1.0)

    def test_rows_running_north_turn_the_module(self):
        found = figures.corners(MODULE, 0)
        self.assertAlmostEqual(max(n for _, n in found) - min(n for _, n in found), 2.0)


if __name__ == "__main__":
    unittest.main()
