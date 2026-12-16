"""Bifacial gain: view factors of the rear face, ground coverage and the declared rear losses."""
import math
import unittest

from pvharness.core.errors import ParameterError
from pvharness.modules.energy_yield.production import domain, parameters
from pvharness.shared import bifacial


class BifacialMethodTest(unittest.TestCase):
    def test_ground_coverage_from_the_projected_width(self):
        tilt, pitch = 30, 4.0
        projected_row = 2.0 * math.cos(math.radians(tilt))
        self.assertAlmostEqual(bifacial.ground_coverage(3, pitch, 2 * pitch + projected_row, tilt), 0.5)
        self.assertEqual(bifacial.ground_coverage(1, None, 2, tilt), 0)

    def test_rear_irradiation_and_gain(self):
        cosine = math.cos(math.radians(30))
        rear = bifacial.rear_irradiation(1800, 700, 0.25, 30, 0.5)
        self.assertAlmostEqual(rear, 0.25 * 1800 * (1 + cosine) / 2 * 0.5 + 700 * (1 - cosine) / 2)
        self.assertAlmostEqual(bifacial.gain_pct(200, 2000, 70, 10, 0), 70 * 0.1 * 0.9)

    def test_a_flat_rear_sees_only_ground_and_no_sky(self):
        self.assertAlmostEqual(bifacial.rear_irradiation(1000, 400, 0.2, 0, 0), 200)


class BifacialInputsTest(unittest.TestCase):
    def test_the_gain_is_a_negative_loss_on_the_dc_side(self):
        self.assertIn("bifacial", domain.DC_SIDE)

    def test_rear_data_only_for_a_bifacial_module(self):
        reader = parameters.ParameterReader
        root = reader(dict(module_faces="monofacial", module_faces_source="s",
                           bifacial=dict(bifaciality_pct=70, rear_shading_pct=5, rear_mismatch_pct=2, source="s")), "p")
        with self.assertRaises(ParameterError):
            parameters._bifacial(root, "monofacial")
        found = parameters._bifacial(root, "bifacial")
        self.assertEqual((found.bifaciality_pct, found.rear_shading_pct), (70, 5))
        self.assertIsNone(parameters._bifacial(reader(dict(), "p"), "bifacial"))
