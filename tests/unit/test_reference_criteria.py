"""Criteria taken from the review of a reference PV project (CHG-228): what a design must not leave unsaid."""
import unittest
from types import SimpleNamespace

from pvharness.core import language
from pvharness.core.errors import ParameterError
from pvharness.modules.electrical_design.ac import checks as ac_checks
from pvharness.modules.electrical_design.ac.parameters import Cable, Install
from pvharness.modules.electrical_design.dc.presenter import Presenter
from pvharness.modules.electrical_design.earthing import checks as earthing_checks
from pvharness.modules.electrical_design.earthing import parameters as earthing_parameters


def earthing(system="TT", bonded=None):
    return SimpleNamespace(earthing_system=system, rcd_ma=30, touch_voltage_v=50, required_earth_ohm=None,
                           masses_on_supply_earth=bonded)


def feeder(resistance_c, insulation="XLPE"):
    install = Install(insulation, "E", 40, 1) if insulation else None
    return SimpleNamespace(feeder=SimpleNamespace(resistance_temperature_c=resistance_c, install=install,
                                                  cables=(Cable(35, 0.524, None),)), fault=None)


class SupplyEarthTest(unittest.TestCase):
    def test_a_tt_arrangement_bonded_to_the_supply_earth_stays_open(self):
        for code in ("es", "en"):
            with language.use(code):
                found = earthing_checks.open_matters(earthing(bonded=True))
                self.assertEqual(len(found), 1)
                self.assertIn("TN", found[0])

    def test_an_independent_or_unknown_earth_says_nothing(self):
        with language.use("en"):
            self.assertEqual(earthing_checks.open_matters(earthing(bonded=False)), [])
            self.assertEqual(earthing_checks.open_matters(earthing(bonded=None)), [])

    def test_a_tn_arrangement_is_not_told_it_is_tn(self):
        with language.use("en"):
            self.assertEqual(len(earthing_checks.open_matters(earthing("TN-S", bonded=True))), 1)  # only "not calculated"

    def test_the_fact_is_a_yes_or_no(self):
        raw = {"earthing_system": "TT", "rcd_ma": 30, "touch_voltage_v": 50}
        self.assertIsNone(earthing_parameters.parse(raw).masses_on_supply_earth)
        self.assertTrue(earthing_parameters.parse({**raw, "masses_on_supply_earth": True}).masses_on_supply_earth)
        with self.assertRaises(ParameterError):
            earthing_parameters.parse({**raw, "masses_on_supply_earth": "yes"})


class ResistanceTemperatureTest(unittest.TestCase):
    def test_a_cold_resistance_makes_the_drop_optimistic(self):
        for code in ("es", "en"):
            with language.use(code):
                found = ac_checks._resistance(feeder(20))
                self.assertIn("20", found)
                self.assertIn("90", found)

    def test_the_service_temperature_closes_it(self):
        self.assertIsNone(ac_checks._resistance(feeder(90)))
        self.assertIsNone(ac_checks._resistance(feeder(70, "PVC")))

    def test_without_a_known_insulation_nothing_is_said(self):
        self.assertIsNone(ac_checks._resistance(feeder(20, None)))


class BifacialFactorTest(unittest.TestCase):
    def factor(self, gain):
        presenter = Presenter.__new__(Presenter)
        presenter.p = SimpleNamespace(cable=SimpleNamespace(bifacial_gain_pct=gain))
        return presenter._current_factor({"current_factor": 1.25})

    def test_the_formula_shows_the_rear_side_gain(self):
        with language.use("en"):
            self.assertEqual(self.factor(10), "1.25 \\cdot 1.1")
        with language.use("es"):
            self.assertEqual(self.factor(10), "1{,}25 \\cdot 1{,}1")

    def test_a_monofacial_module_keeps_the_factor_alone(self):
        with language.use("en"):
            self.assertEqual(self.factor(0), "1.25")


if __name__ == "__main__":
    unittest.main()
