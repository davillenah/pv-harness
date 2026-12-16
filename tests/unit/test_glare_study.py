"""Glint and glare study (CHG-267)."""
import unittest

import numpy as np

from pvharness.core.errors import ParameterError
from pvharness.modules.glare_study import domain, parameters

RECEPTOR = {"name": "Zenith", "kind": "Test", "bearing_deg": 0, "elevation_deg": 89.5, "source": "survey"}
BEAM = {"tolerance_deg": 2, "source": "criterion"}


class GlareStudyTest(unittest.TestCase):
    def test_a_mirror_reflects_about_its_normal(self):
        n = domain.normal(0, 0)
        np.testing.assert_allclose(domain.reflected(np.array([[0.6, 0.0, 0.8]]), n), [[-0.6, 0.0, 0.8]], atol=1e-12)
        np.testing.assert_allclose(domain.normal(90, 90), [1, 0, 0], atol=1e-12)

    def test_a_flat_mirror_on_the_equator_sends_the_noon_sun_of_the_equinoxes_straight_up(self):
        p = parameters.parse({"receptors": [RECEPTOR], "beam": BEAM, "step_minutes": 2})
        exposure, = domain.run(p, 0, 0, 0)
        self.assertGreater(exposure.minutes, 0)
        self.assertTrue({3, 9} <= set(exposure.months))
        self.assertNotIn(6, exposure.months)  # the June sun is 23° away from the zenith
        self.assertAlmostEqual((exposure.first_hour + exposure.last_hour) / 2, 12, delta=0.1)

    def test_a_receptor_behind_the_plane_never_gets_the_reflection(self):
        p = parameters.parse({"receptors": [{**RECEPTOR, "elevation_deg": -60}], "beam": BEAM})
        exposure, = domain.run(p, -33, 30, 0)
        self.assertEqual((exposure.minutes, exposure.days, exposure.first_hour), (0, 0, None))

    def test_receptors_and_tolerance_need_names_and_sources(self):
        for raw in ({"receptors": [], "beam": BEAM}, {"receptors": [{**RECEPTOR, "source": ""}], "beam": BEAM},
                    {"receptors": [RECEPTOR, RECEPTOR], "beam": BEAM},
                    {"receptors": [RECEPTOR], "beam": {"tolerance_deg": 2}}):
            with self.subTest(raw=raw), self.assertRaises(ParameterError):
                parameters.parse(raw)


if __name__ == "__main__":
    unittest.main()
