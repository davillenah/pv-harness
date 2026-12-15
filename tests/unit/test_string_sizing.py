"""Each string with its own section, and the longer strings shared among the inverters (CHG-252)."""
import unittest

from pvharness.core.errors import ParameterError
from pvharness.knowledge import cable_tables
from pvharness.modules.electrical_design.dc import domain, parameters
from pvharness.shared import strings
from tests.unit.test_dc_design import INVERTER, MODULE, PLAN, cable_raw


class BalancedPlanTest(unittest.TestCase):
    def test_the_longer_strings_are_shared_among_the_inverters(self):
        plan = strings.plan(100, strings.Inputs(2, 4, 1))
        self.assertEqual(plan, ((13, 13, 12, 12), (13, 13, 12, 12)))

    def test_an_odd_count_of_longer_strings_leaves_one_more_on_the_first(self):
        plan = strings.plan(99, strings.Inputs(2, 4, 1))
        self.assertEqual([sum(i) for i in plan], [50, 49])

    def test_one_inverter_keeps_the_longer_strings_first(self):
        self.assertEqual(strings.plan(37, strings.Inputs(1, 3, 1)), ((13, 12, 12),))

    def test_strings_on_one_mppt_stay_identical(self):
        for inverter in strings.plan(100, strings.Inputs(2, 2, 2)):
            self.assertEqual(inverter[0], inverter[1])
            self.assertEqual(inverter[2], inverter[3])


class PerStringSectionTest(unittest.TestCase):
    def study(self, **changes):
        p = parameters.parse(cable_raw(**changes))
        site = domain.Site(MODULE, INVERTER, PLAN, 1.154, 134.0, 1.25, cable_tables=cable_tables.load())
        return domain.run(p, site)

    def test_uniform_is_the_default(self):
        self.assertEqual(parameters.parse(cable_raw()).cable.sizing, "uniform")
        study = self.study()
        self.assertEqual({s.section_mm2 for s in study.strings}, {study.section_mm2})
        self.assertFalse(study.per_string)

    def test_each_string_takes_the_smallest_section_that_meets_its_drop(self):
        study = self.study(sizing="per_string", max_drop_pct=1.5)
        self.assertTrue(study.per_string)  # the fixture gives 4 and 6 mm2
        sections = parameters.parse(cable_raw(sizing="per_string")).cable.sections_mm2
        for s in study.strings:
            self.assertLessEqual(s.drops[s.section_mm2], 1.5)
            smaller = [x for x in sections if x < s.section_mm2 and x >= study.sections[0]]
            self.assertTrue(all(s.drops[x] > 1.5 for x in smaller))
        self.assertEqual(study.section_mm2, max(s.section_mm2 for s in study.strings))
        self.assertAlmostEqual(study.drop_max_pct, max(s.drops[s.section_mm2] for s in study.strings))

    def test_per_string_never_uses_more_copper_than_uniform(self):
        uniform, own = self.study(max_drop_pct=1.5), self.study(sizing="per_string", max_drop_pct=1.5)
        self.assertTrue(all(a.section_mm2 <= b.section_mm2 for a, b in zip(own.strings, uniform.strings)))
        self.assertGreaterEqual(own.loss_pct, uniform.loss_pct)

    def test_an_unknown_sizing_is_refused(self):
        with self.assertRaises(ParameterError):
            parameters.parse(cable_raw(sizing="by_length"))

    def test_the_sections_are_said_as_a_list(self):
        self.assertEqual(domain.joined((4, 6, 10), "y"), "4, 6 y 10")
        self.assertEqual(domain.joined((6,), "y"), "6")


if __name__ == "__main__":
    unittest.main()
