import unittest

from pvharness.core.registry import Registry
from pvharness.modules.consolidated_report import facts


class ObstacleRangeTest(unittest.TestCase):
    def test_the_consolidated_report_does_not_need_an_obstacle_range(self):
        manifest = Registry.discover().get("consolidated-report")
        self.assertNotIn("shading.obstacle_loss_min", manifest.requires)

    def test_a_missing_range_is_shown_as_a_dash(self):
        self.assertEqual(facts._optional({}, "shading.obstacle_loss_max"), "–")


if __name__ == "__main__":
    unittest.main()
