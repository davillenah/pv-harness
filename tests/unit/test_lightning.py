import copy
from dataclasses import replace
import math
import unittest
from pathlib import Path

from pvharness.core.errors import ParameterError
from pvharness.core.storage import read_json
from pvharness.modules.electrical_design.earthing import parameters
from pvharness.shared import lightning

EXAMPLE = Path(__file__).resolve().parents[2] / "examples" / "ground-mounted" / ".pvharness" / "inputs" / "electrical-design.json"


def raw():
    return copy.deepcopy(read_json(EXAMPLE)["earthing"])


class LightningRiskTest(unittest.TestCase):
    def test_collection_area_of_a_rectangular_structure(self):
        self.assertAlmostEqual(lightning.collection_area(40, 20, 2.5), 800 + 2 * 7.5 * 60 + math.pi * 7.5 ** 2)

    def test_components_of_the_example_by_hand(self):
        declared = replace(parameters.parse(raw()).lightning, length_m=40, width_m=20, height_m=2.5)
        found = lightning.risk(declared)
        nd = 2 * lightning.collection_area(40, 20, 2.5) * 1e-6
        nl = 2 * 40 * 300 * 0.5 * 0.5 * 1 * 1e-6
        la, lb = 0.01 * 0.01 * 0.01, 1 * 0.001 * 1 * 0.02 * 0.01
        self.assertAlmostEqual(found.nd, nd)
        self.assertAlmostEqual(found.nl, nl)
        self.assertAlmostEqual(found.ra, nd * 1 * 1 * la)
        self.assertAlmostEqual(found.rb, nd * 1 * lb)
        self.assertAlmostEqual(found.ru, nl * 1 * 0.02 * 1 * 1 * la)
        self.assertAlmostEqual(found.rv, nl * 0.02 * 1 * 1 * lb)
        self.assertAlmostEqual(found.r1, found.ra + found.rb + found.ru + found.rv)

    def test_several_measures_multiply(self):
        self.assertAlmostEqual(lightning.product("touch_pta", ("warning_notices", "insulation_of_exposed_parts")), 1e-3)

    def test_pld_by_shield_and_withstand_voltage(self):
        self.assertEqual(lightning.pld("shield_1_to_5_ohm_km", 4), 0.3)
        with self.assertRaises(ParameterError):
            lightning.pld("shield_1_to_5_ohm_km", 3)

    def test_separation_distance(self):
        self.assertAlmostEqual(lightning.separation("III", 4, "solid", 10), 0.04 * 0.44 / 0.5 * 10)
        self.assertAlmostEqual(lightning.separation("I", 1, "air", 5), 0.08 * 1 * 5)


class LightningInputsTest(unittest.TestCase):
    def test_unknown_key_is_refused(self):
        bad = raw()
        bad["lightning"]["location"] = "valley"
        with self.assertRaisesRegex(ParameterError, "valley"):
            parameters.parse(bad)

    def test_an_external_lps_needs_the_separation_data(self):
        bad = raw()
        bad["lightning"]["protection"]["lps"] = "III"
        with self.assertRaisesRegex(ParameterError, "separation"):
            parameters.parse(bad)
        bad["lightning"]["separation"] = {"lps_class": "III", "down_conductors": 4, "material": "air", "length_m": 10,
                                          "clearance_m": 0.5}
        self.assertEqual(parameters.parse(bad).lightning.separation.down_conductors, 4)

    def test_without_the_data_the_section_stays_open(self):
        data = raw()
        del data["lightning"]
        self.assertIsNone(parameters.parse(data).lightning)


if __name__ == "__main__":
    unittest.main()
