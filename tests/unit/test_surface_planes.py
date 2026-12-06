import unittest

from pvharness.modules.surface_planes import domain
from pvharness.shared import hourly

MONTH = dict(delta=0.0, ws=90.0, H=5.0, Hd=1.5, days=30)
REFERENCE = hourly.Plane(-33.0, 20, 0, 0.2)


class SurfacePlanesTest(unittest.TestCase):
    def test_surfaces_on_the_reference_plane_lose_nothing(self):
        study = domain.run([MONTH], REFERENCE, [dict(name="a", kwp=4.0)])
        self.assertAlmostEqual(study.loss_pct, 0.0)

    def test_a_surface_facing_away_loses_energy_in_proportion_to_its_power(self):
        away = dict(name="b", kwp=4.0, tilt_deg=20, azimuth_deg=180)
        whole = domain.run([MONTH], REFERENCE, [away]).loss_pct
        half = domain.run([MONTH], REFERENCE, [dict(name="a", kwp=4.0), away]).loss_pct
        self.assertGreater(whole, 0)
        self.assertAlmostEqual(half, whole / 2)


if __name__ == "__main__":
    unittest.main()
