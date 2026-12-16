"""Capacity test: expected AC power at the reporting conditions, acceptance and sensor counts."""
import copy
import unittest

from pvharness.core.errors import ParameterError
from pvharness.modules.capacity_test import domain, parameters

DESIGN = dict(kwp=100.0, ac_kw=80.0, efficiency=0.97, g_pmax_pct=-0.35, nmot_c=45.0, nmot_ambient_c=20.0,
              nmot_irradiance=800.0, dc_loss_pct=1.0, ac_loss_pct=0.5)
RAW = dict(reporting=dict(irradiance_wm2=800, ambient_c=20, source="s"),
           acceptance=dict(tolerance_pct=5, test_derate_pct=0, min_irradiance_wm2=400, days=3, source="s"),
           monitoring=dict(accuracy_class="B", source="s",
                           sensors=[dict(quantity="poa", per_mwp=2, minimum=1, source="s"),
                                    dict(quantity="ac", per_mwp=0, minimum=1, source="s")]))


class CapacityTestTest(unittest.TestCase):
    def test_expected_power_at_the_reporting_conditions(self):
        study = domain.run(parameters.parse(RAW), DESIGN)
        self.assertAlmostEqual(study.cell_c, 45)
        dc = 100 * 0.8 * (1 - 0.0035 * 20) * 0.99
        self.assertAlmostEqual(study.dc_kw, dc)
        self.assertAlmostEqual(study.expected_kw, dc * 0.97 * 0.995)
        self.assertAlmostEqual(study.acceptance_kw, study.expected_kw * 0.95)
        self.assertFalse(study.limited)

    def test_the_inverter_rating_caps_the_expected_power(self):
        study = domain.run(parameters.parse(RAW), dict(DESIGN, ac_kw=50))
        self.assertEqual(study.expected_kw, 50)
        self.assertTrue(study.limited)

    def test_sensor_counts_grow_with_the_array(self):
        counts = [s.count for s in domain.run(parameters.parse(RAW), dict(DESIGN, kwp=1600)).sensors]
        self.assertEqual(counts, [4, 1])

    def test_every_criterion_has_a_source(self):
        for section in ("reporting", "acceptance", "monitoring"):
            data = copy.deepcopy(RAW)
            data[section]["source"] = ""
            with self.subTest(section=section), self.assertRaises(ParameterError):
                parameters.parse(data)
