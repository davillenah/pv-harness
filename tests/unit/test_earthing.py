import unittest

from pvharness.core import language
from pvharness.core.errors import ParameterError
from pvharness.modules.ac_design import checks, earthing

VALUES = dict(EARTHING="TN-S", RCD_MA="30", RCD_A="0.03", TOUCH_V="50", RA_MAX="1666", SECTION="6")


class Parameters:
    supply_transformers = ()
    nominal_voltage_v = 400
    earthing_system = "TN-S"


class Context:
    source = None
    load = {}
    connection, grid = "zero-export", {}


class EarthingTest(unittest.TestCase):
    def test_each_family_gives_the_same_markers(self):
        for code in ("es", "en"):
            with language.use(code):
                found = {s: set(earthing.markers(s, dict(VALUES, EARTHING=s))) for s in ("TT", "TN-S", "IT")}
            self.assertEqual(len({frozenset(v) for v in found.values()}), 1)

    def test_a_tn_report_does_not_claim_the_tt_criterion(self):
        with language.use("en"):
            text = " ".join(earthing.markers("TN-S", VALUES).values())
        self.assertIn("fault loop impedance", text)
        self.assertNotIn("R_A", text)

    def test_other_arrangements_stay_open(self):
        with language.use("en"):
            self.assertTrue(any("TN-S" in m for m in checks.open_matters(Parameters(), Context())))

    def test_an_unknown_arrangement_is_refused(self):
        with self.assertRaises(ParameterError):
            earthing.family("XY")


if __name__ == "__main__":
    unittest.main()
