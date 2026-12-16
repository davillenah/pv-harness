"""Trackers that follow the slope of the ground (CHG-270)."""
import math
import unittest

from pvharness.core.errors import ParameterError
from pvharness.modules.tracker_geometry import domain, parameters

TERRAIN = {"blocks": [{"name": "A", "trackers": 2, "axis_slope_pct": 5, "cross_slope_deg": 2},
                      {"name": "B", "trackers": 1, "axis_slope_pct": -15, "cross_slope_deg": 8}],
           "max_axis_slope_pct": 10, "max_cross_slope_deg": 5, "source": "datasheet"}
TRACKING = domain.Tracking(180, 60, True, 0.4)


class TrackerTerrainTest(unittest.TestCase):
    def setUp(self):
        reader = parameters.ParameterReader({"terrain": TERRAIN}, "tracker-geometry")
        self.terrain = parameters._terrain(reader)

    def test_each_block_takes_its_own_slopes_and_is_checked_against_the_admissible_ones(self):
        a, b = domain.terrain_blocks(self.terrain, TRACKING, -33, range(-6, 7))
        self.assertAlmostEqual(a.axis_tilt_deg, math.degrees(math.atan(0.05)))
        self.assertTrue(a.axis_ok and a.cross_ok)
        self.assertFalse(b.axis_ok or b.cross_ok)
        self.assertGreater(b.backtracked_hours, 0)

    def test_the_cross_slope_changes_the_backtracking(self):
        flat = dict(TERRAIN, blocks=[{"name": "F", "trackers": 1, "axis_slope_pct": 0, "cross_slope_deg": 0},
                                     {"name": "S", "trackers": 1, "axis_slope_pct": 0, "cross_slope_deg": 10}],
                    max_cross_slope_deg=20)
        terrain = parameters._terrain(parameters.ParameterReader({"terrain": flat}, "tracker-geometry"))
        f, s = domain.terrain_blocks(terrain, TRACKING, -33, [x / 2 for x in range(-12, 13)])
        self.assertNotEqual((f.backtracked_hours, round(f.max_shaded_pct, 6)),
                            (s.backtracked_hours, round(s.max_shaded_pct, 6)))

    def test_blocks_need_names_and_the_slopes_their_source(self):
        for change in ({"source": ""}, {"blocks": []}, {"blocks": [TERRAIN["blocks"][0]] * 2}):
            reader = parameters.ParameterReader({"terrain": {**TERRAIN, **change}}, "tracker-geometry")
            with self.subTest(change=change), self.assertRaises(ParameterError):
                parameters._terrain(reader)
        self.assertIsNone(parameters._terrain(parameters.ParameterReader({}, "tracker-geometry")))


if __name__ == "__main__":
    unittest.main()
