import unittest

from pvharness.core.errors import SelectionError
from pvharness.modules.battery_circuit import domain, parameters

RAW = dict(bus=dict(nominal_voltage_v=48, minimum_voltage_v=44), inverter_efficiency=0.9, controller_margin=1.25,
           protection=dict(margin=1.25, ratings_a=[100, 200, 400]),
           cable=dict(length_m=2, resistivity_ohm_mm2_m=0.0225, max_drop_pct=1.5,
                      options=[dict(section_mm2=35, ampacity_a=150), dict(section_mm2=120, ampacity_a=330)]))


class BatteryCircuitTest(unittest.TestCase):
    def test_currents_follow_the_voltages(self):
        study = domain.run(parameters.parse(RAW), 3.0, 4.0)
        self.assertAlmostEqual(study.discharge_a, 3000 / (0.9 * 44))
        self.assertAlmostEqual(study.controller_a, 4000 / 48 * 1.25)

    def test_the_conductor_carries_the_protection(self):
        study = domain.run(parameters.parse(RAW), 3.0, 4.0)
        self.assertEqual((study.protection_a, study.section_mm2, study.cable_ok), (200, 120, True))

    def test_a_current_beyond_every_rating_is_refused(self):
        with self.assertRaises(SelectionError):
            domain.run(parameters.parse(RAW), 30.0, 4.0)


if __name__ == "__main__":
    unittest.main()
