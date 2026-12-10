import copy
import math
import unittest
from pathlib import Path

from pvharness.core.errors import ParameterError
from pvharness.core.storage import read_json
from pvharness.modules.electrical_design.ac import coordination, parameters

EXAMPLE = Path(__file__).resolve().parents[2] / "examples" / "ground-mounted" / ".pvharness" / "inputs" / "electrical-design.json"


def parsed(**changes):
    raw = copy.deepcopy(read_json(EXAMPLE)["ac"])
    for key, value in changes.items():
        if value is None:
            raw.pop(key, None)
        else:
            raw[key] = value
    return parameters.parse(raw)


class SelectivityTest(unittest.TestCase):
    def test_total_up_to_the_limit_of_the_manufacturer_table(self):
        found = parsed().selectivity
        self.assertTrue(coordination.selectivity_ok(found, found.limit_ka))
        self.assertFalse(coordination.selectivity_ok(found, found.limit_ka + 0.01))

    def test_absent_data_leave_it_open(self):
        self.assertIsNone(parsed(selectivity=None).selectivity)


class RacewayTest(unittest.TestCase):
    def test_fill_of_a_conduit_and_of_a_tray(self):
        tray, conduit = parsed().raceways
        self.assertAlmostEqual(tray.area_mm2, 200 * 50)
        self.assertAlmostEqual(tray.cable_area_mm2, 2 * math.pi * 24 ** 2 / 4 + 2 * math.pi * 12 ** 2 / 4)
        self.assertAlmostEqual(conduit.area_mm2, math.pi * 32 ** 2 / 4)
        self.assertAlmostEqual(conduit.fill_pct, 6 * 6.2 ** 2 / 32 ** 2 * 100)
        self.assertTrue(tray.ok and conduit.ok)

    def test_an_overfilled_raceway_fails(self):
        raceway = {"name": "x", "kind": "conduit", "inner_diameter_mm": 20, "cables": [{"diameter_mm": 10, "count": 3}],
                   "fill_limit_pct": 40, "limit_source": "rule"}
        self.assertFalse(parsed(raceways=[raceway]).raceways[0].ok)  # 75 %

    def test_unknown_kind_is_refused(self):
        with self.assertRaises(ParameterError):
            parsed(raceways=[{"name": "x", "kind": "duct", "cables": [], "fill_limit_pct": 40, "limit_source": "r"}])


class CommunicationsTest(unittest.TestCase):
    def test_response_time_against_the_utility_requirement(self):
        found = parsed().communications
        self.assertTrue(found.ok)
        slow = dict(read_json(EXAMPLE)["ac"]["communications"], response_time_s=5.0)
        self.assertFalse(parsed(communications=slow).communications.ok)


if __name__ == "__main__":
    unittest.main()
