"""Cables in direct sunlight carry the additional factor of AEA 90364-7-771, 771.16.2.3.2 (CHG-249)."""
import unittest
from dataclasses import replace

from pvharness.core.errors import ParameterError
from pvharness.knowledge import cable_tables
from pvharness.modules.electrical_design.ac import domain as ac_domain, parameters as ac_parameters
from pvharness.modules.electrical_design.dc import domain as dc_domain, parameters as dc_parameters
from tests.unit.test_ac_design import feeder_raw
from tests.unit.test_dc_design import INVERTER, MODULE, PLAN, cable_raw


class SunFactorTest(unittest.TestCase):
    def test_the_stored_factor_is_the_one_of_the_standard(self):
        self.assertEqual(cable_tables.load_sun_factor(), 0.85)

    def dc(self, **changes):
        p = dc_parameters.parse(cable_raw(**dict({"max_drop_pct": 5.0}, **changes)))
        if p.cable.sun_exposed:
            p = replace(p, cable=replace(p.cable, sun_factor=cable_tables.load_sun_factor()))
        site = dc_domain.Site(MODULE, INVERTER, PLAN, 1.154, 134.0, 1.25, cable_tables=cable_tables.load())
        return dc_domain.run(p, site)

    def test_a_dc_cable_in_the_sun_carries_the_factor(self):
        shaded, exposed = self.dc(), self.dc(sun_exposed=True)
        self.assertAlmostEqual(exposed.ampacity_a, shaded.ampacity_a * 0.85)
        self.assertEqual(exposed.ampacity_factor, shaded.ampacity_factor)  # the temperature factor stays apart

    def test_a_dc_cable_is_in_the_shade_unless_declared(self):
        self.assertFalse(dc_parameters.parse(cable_raw()).cable.sun_exposed)

    def test_the_flag_is_a_boolean(self):
        with self.assertRaises(ParameterError):
            dc_parameters.parse(cable_raw(sun_exposed="yes"))
        with self.assertRaises(ParameterError):
            ac_parameters.parse(feeder_raw(sun_exposed=1))

    def test_an_ac_feeder_in_the_sun_carries_the_factor(self):
        p = ac_parameters.parse(feeder_raw(sun_exposed=True))
        p = replace(p, tables=cable_tables.load_feeder(), feeder=replace(p.feeder, sun_factor=0.85))
        cables = ac_domain.exposed(ac_domain.resolved_cables(p), p.feeder)
        self.assertAlmostEqual(cables[0].ampacity_a, 119 * 0.91 * 0.85)  # XLPE, method C, 25 mm2, 40 C, in the sun

    def test_a_shaded_ac_feeder_keeps_its_ampacity(self):
        p = replace(ac_parameters.parse(feeder_raw()), tables=cable_tables.load_feeder())
        cables = ac_domain.resolved_cables(p)
        self.assertEqual(ac_domain.exposed(cables, p.feeder), cables)


if __name__ == "__main__":
    unittest.main()
