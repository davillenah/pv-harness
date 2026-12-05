import unittest

from pvharness.core.errors import ParameterError
from pvharness.modules.dc_design import context, domain, parameters
from tests.support import raw_inputs

MODULE = domain.Module(580, 43.0, 13.49, 14.24, 25, 55.0, 46.2, 38.3)
INVERTER = domain.Inverter(1000, 150, 850, 360, 36, 55, 3, 2)
PLAN = ((15, 15, 14, 14), (14, 14, 14, 14))


def site(plan=PLAN, length=134.0):
    return domain.Site(MODULE, INVERTER, plan, 1.154, length, 1.25)


class DcDesignTest(unittest.TestCase):
    def setUp(self):
        self.p = parameters.parse(raw_inputs("dc-design"))

    def test_string_limits(self):
        bounds = domain.limits(MODULE, INVERTER)
        self.assertEqual((bounds.max_by_voltage, bounds.max_by_mppt, bounds.min_full_load), (18, 18, 10))

    def test_strings_cover_the_row_without_overlap(self):
        strings = domain.run(self.p, site()).strings
        self.assertEqual([s.first for s in strings][1:], [s.last + 1 for s in strings][:-1])
        self.assertEqual(strings[-1].last, 114)

    def test_inverter_position_follows_the_structure_length(self):
        self.assertEqual(domain.run(self.p, site(length=200.0)).inverter_x_m, 100.0)

    def test_section_meets_the_drop_limit(self):
        study = domain.run(self.p, site())
        self.assertTrue(study.drop_ok)
        self.assertGreaterEqual(study.section_mm2, self.p.cable.minimum_section_mm2)

    def test_too_long_strings_are_reported(self):
        self.assertFalse(domain.run(self.p, site(((20, 20),))).voltages_ok)

    def test_missing_catalogue_data_is_explained(self):
        with self.assertRaisesRegex(ParameterError, "imp_a"):
            context.build({"pv_module.datasheet": {"id": "X", "voc_v": 1, "vmp_v": 1, "isc_a": 1, "series_fuse_a": 1,
                                                   "g_pmax_pct": 1, "g_voc_pct": 1, "max_voltage_v": 1},
                           "pv_module.electrical": {}, "inverter.unit": {}})


if __name__ == "__main__":
    unittest.main()
