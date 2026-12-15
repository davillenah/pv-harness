"""Commissioning protocol: expected string values, tolerance bands and the insulation test row."""
import copy
import unittest

from pvharness.core.errors import ParameterError
from pvharness.modules.commissioning import domain, parameters

SHEET = dict(voc_v=40.0, isc_a=10.0, g_voc_pct=-0.3, g_isc_pct=0.05)
STRINGS = [dict(string="S1", inverter=1, mppt=1, modules=["M1"] * 20),
           dict(string="S2", inverter=1, mppt=2, modules=["M2"] * 10)]
RAW = dict(reference=dict(irradiance_wm2=800, cell_temperature_c=45, source="s"),
           tolerance=dict(voc_pct=5, isc_pct=10, source="s"),
           insulation=dict(basis="voc_cold_max", source="s",
                           rows=[dict(up_to_v=120, test_voltage_v=250, min_mohm=0.5),
                                 dict(up_to_v=500, test_voltage_v=500, min_mohm=1),
                                 dict(up_to_v=1000, test_voltage_v=1000, min_mohm=1)]))


def raw(**changes):
    data = copy.deepcopy(RAW)
    for section, values in changes.items():
        data[section].update(values)
    return data


class CommissioningTest(unittest.TestCase):
    def study(self, data=RAW, voc_cold=900.0):
        return domain.run(parameters.parse(data), SHEET, STRINGS, voc_cold)

    def test_expected_values_follow_temperature_and_irradiance(self):
        s1, s2 = self.study().strings
        self.assertAlmostEqual(s1.voc_ref_v, 20 * 40 * (1 - 0.003 * 20))
        self.assertAlmostEqual(s2.voc_stc_v, 400)
        self.assertAlmostEqual(s1.isc_ref_a, 10 * 0.8 * (1 + 0.0005 * 20))
        self.assertAlmostEqual(s1.voc_low_v, s1.voc_ref_v * 0.95)
        self.assertAlmostEqual(s1.isc_high_a, s1.isc_ref_a * 1.10)

    def test_the_system_voltage_selects_the_insulation_row(self):
        self.assertEqual(self.study(voc_cold=900).insulation.test_voltage_v, 1000)
        self.assertEqual(self.study(voc_cold=480).insulation.test_voltage_v, 500)
        self.assertIsNone(self.study(voc_cold=1100).insulation)

    def test_the_stc_basis_uses_the_longest_string(self):
        study = self.study(raw(insulation=dict(basis="voc_stc", factor=1.25)), voc_cold=0)
        self.assertAlmostEqual(study.system_voltage_v, 1000)
        self.assertEqual(study.insulation.test_voltage_v, 1000)

    def test_every_limit_says_where_it_comes_from(self):
        for section in ("reference", "tolerance", "insulation"):
            with self.subTest(section=section), self.assertRaises(ParameterError):
                parameters.parse(raw(**{section: dict(source=" ")}))

    def test_rows_in_rising_order_and_a_known_basis(self):
        rows = list(reversed(RAW["insulation"]["rows"]))
        with self.assertRaises(ParameterError):
            parameters.parse(raw(insulation=dict(rows=rows)))
        with self.assertRaises(ParameterError):
            parameters.parse(raw(insulation=dict(basis="other")))
