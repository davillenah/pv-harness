"""Strings in groups with bypass boxes, raceway counts from the design and breakers in another board (CHG-247)."""
import unittest

from pvharness.core.errors import ParameterError
from pvharness.knowledge import cable_tables
from pvharness.modules.electrical_design.ac import coordination, parameters as ac_parameters
from pvharness.modules.electrical_design.dc import domain, parameters
from tests.unit.test_ac_design import feeder_raw
from tests.unit.test_dc_design import INVERTER, MODULE, PLAN, cable_raw

BYPASS = {"modules_per_group": 2, "extension_m_per_group": 3, "switch_rating_a": 32, "fuse_rating_a": 30,
          "fuse_loss_w": 1.2, "switch_loss_w": 0.3, "source": "test"}


def study(**changes):
    site = domain.Site(MODULE, INVERTER, PLAN, 1.154, 134.0, 1.25, cable_tables=cable_tables.load())
    return domain.run(parameters.parse(cable_raw(**changes)), site)


class BypassGroupsTest(unittest.TestCase):
    def test_the_remainder_joins_the_far_group(self):
        self.assertEqual(domain.groups(13, 2), 6)
        self.assertEqual(domain.groups(12, 2), 6)

    def test_the_bypass_section_is_required_with_its_wiring(self):
        with self.assertRaises(ParameterError):
            parameters.parse(cable_raw(wiring="bypass_groups"))
        with self.assertRaises(ParameterError):
            parameters.parse(cable_raw(wiring="star"))

    def test_trunk_and_return_run_to_the_far_end(self):
        series, grouped = study(extra_length_m=10), study(extra_length_m=10, wiring="bypass_groups", bypass=BYPASS)
        for a, b in zip(series.strings, grouped.strings):
            near = (a.length_m - 10) - (b.length_m - 10 - domain.groups(b.modules, 2) * 3)
            self.assertLessEqual(a.length_m, b.length_m)
            self.assertGreaterEqual(b.length_m, 10 + domain.groups(b.modules, 2) * 3)
            self.assertLessEqual(near, 0)

    def test_boxes_fuses_and_their_loss(self):
        found = study(extra_length_m=10, wiring="bypass_groups", bypass=BYPASS)
        boxes = sum(domain.groups(s.modules, 2) for s in found.strings)
        self.assertEqual((found.bypass.boxes, found.bypass.fuses), (boxes, 2 * boxes))
        field = sum(s.kwp for s in found.strings) * 1000
        self.assertAlmostEqual(found.bypass.loss_pct, (2 * boxes * 1.2 + boxes * 0.3) / field * 100)
        self.assertAlmostEqual(found.loss_pct, found.cable_loss_pct + found.bypass.loss_pct)

    def test_ratings_are_checked(self):
        weak = dict(BYPASS, switch_rating_a=10, fuse_rating_a=500)
        found = study(extra_length_m=10, wiring="bypass_groups", bypass=weak)
        self.assertFalse(found.bypass.switch_ok)
        self.assertFalse(found.bypass.fuse_ok)


class DropTemperatureTest(unittest.TestCase):
    def test_the_drop_uses_the_service_temperature_when_given(self):
        hot, warm = study(), study(drop_temperature_c=60)
        self.assertLess(warm.strings[0].drops[4], hot.strings[0].drops[4])
        cable = parameters.parse(cable_raw(drop_temperature_c=60)).cable
        self.assertEqual(cable.conductor_temperature_c, 120)  # the ampacity still reads the rated temperature


class RacewayCountTest(unittest.TestCase):
    def test_counts_come_from_the_strings_and_the_inverters(self):
        raw = feeder_raw()
        raw["raceways"] = [{"name": "tray", "kind": "tray", "width_mm": 150, "depth_mm": 50, "fill_limit_pct": 40,
                            "limit_source": "test", "cables": [{"diameter_mm": 8.5, "dc_section_mm2": 10},
                                                               {"diameter_mm": 6, "dc_section_mm2": 4},
                                                               {"diameter_mm": 29, "per_inverter": 1}]}]
        p = ac_parameters.parse(raw)
        strings = [{"section_mm2": 10}, {"section_mm2": 4}, {"section_mm2": 4}]
        (tray,) = coordination.resolved(p.raceways, strings, 2)
        self.assertEqual(tray.cables, ((8.5, 2), (6, 4), (29, 2)))


class ExternalBoardTest(unittest.TestCase):
    def test_an_external_board_is_named(self):
        raw = dict(feeder_raw(), board={"external": True, "name": "board of the load"})
        self.assertEqual(ac_parameters.parse(raw).board, "board of the load")

    def test_an_own_board_is_the_default(self):
        self.assertIsNone(ac_parameters.parse(feeder_raw()).board)
        self.assertIsNone(ac_parameters.parse(dict(feeder_raw(), board={"external": False, "name": "x"})).board)


if __name__ == "__main__":
    unittest.main()
