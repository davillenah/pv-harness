import unittest

import numpy as np

from pvharness.core.errors import ParameterError
from pvharness.modules.shading_wallace import domain, parameters, sky
from tests.support import raw_inputs

TANK = {"name": "tank", "x_m": -3.0, "y_m": 10.0, "radius_m": 8.0}


def site(obstacles=(TANK,)):
    return domain.Site(-35.0, 28.0, 114, 132.8, 134.0, obstacles, {5.0: 1.7})


class WallaceTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.p = parameters.parse(raw_inputs("shading-wallace"))
        cls.study = domain.run(cls.p, site())

    def test_table_adds_up_to_the_whole_year(self):
        self.assertAlmostEqual(self.study.table_total, 100, delta=0.1)

    def test_groups_cover_every_module(self):
        self.assertEqual(sum(last - first + 1 for first, last, _ in self.study.groups), 114)

    def test_loss_falls_away_from_the_obstacle(self):
        losses = self.study.heights[5.0].by_group
        self.assertGreater(losses[0], losses[-1])

    def test_open_sky_loses_nothing(self):
        self.assertEqual(domain.run(self.p, site(())).heights[5.0].loss_pct, 0)

    def test_fully_covered_sky_loses_everything(self):
        cells = sky.Sky(-35.0, self.p.declinations)
        self.assertAlmostEqual(cells.loss(np.full_like(sky.AZIMUTHS, 90.0), self.p.table), 100, delta=0.5)

    def test_prepared_skies_give_the_same_study_as_building_them(self):
        import tempfile
        from pathlib import Path

        from pvharness.core.derived_cache import DerivedCache
        from pvharness.modules.shading_wallace.module import ShadingWallaceModule
        with tempfile.TemporaryDirectory() as folder:
            cache = DerivedCache(Path(folder))
            for _ in range(2):
                prepared = ShadingWallaceModule().derive(self.p, {"site.latitude": -35.0}, cache)
                self.assertEqual(domain.run(prepared, site()).heights[5.0].loss_pct, self.study.heights[5.0].loss_pct)
            self.assertEqual((cache.hits, cache.misses), (2, 2))

    def test_published_example_is_reproduced_closely(self):
        self.assertAlmostEqual(self.study.validation_pct, self.p.validation.published_pct, delta=3.5)

    def test_incomplete_table_is_rejected(self):
        raw = raw_inputs("shading-wallace")
        del raw["reference_table"]["columns"]["14"]
        with self.assertRaises(ParameterError):
            parameters.parse(raw)


if __name__ == "__main__":
    unittest.main()
