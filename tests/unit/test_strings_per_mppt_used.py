"""CHG-251: the design may connect fewer strings to each MPPT than the data sheet allows."""
import unittest

from pvharness.core.errors import ParameterError
from pvharness.core.parameters import ParameterReader
from pvharness.modules.electrical_design.inverter.parameters import INVERTER_NUMBERS, _inverter
from pvharness.shared import strings

UNIT = dict({name: 1 for name in INVERTER_NUMBERS}, id="I-01", brand="B", model="M", protection="IP65",
            mppt_count=6, mppt_used=4, strings_per_mppt=2)


def parse(**extra):
    return _inverter(ParameterReader(dict(UNIT, **extra), "inverter"))


class StringsPerMpptUsedTest(unittest.TestCase):
    def test_the_data_sheet_value_is_used_when_the_design_does_not_choose(self):
        self.assertEqual(parse().value("strings_per_mppt_used"), 2)

    def test_one_string_per_mppt_gives_long_strings(self):
        unit = parse(strings_per_mppt_used=1)
        plan = strings.plan(100, strings.Inputs(2, int(unit.value("mppt_used")), unit.value("strings_per_mppt_used")))
        self.assertEqual(sorted(n for inverter in plan for n in inverter), [12, 12, 12, 12, 13, 13, 13, 13])

    def test_more_than_the_inputs_of_the_data_sheet_is_refused(self):
        with self.assertRaises(ParameterError):
            parse(strings_per_mppt_used=3)


if __name__ == "__main__":
    unittest.main()
