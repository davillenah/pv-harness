"""Inspection and test plan and decommissioning plan (CHG-266)."""
import unittest

from pvharness.core.errors import ParameterError
from pvharness.modules.decommissioning_plan import domain as decommissioning, parameters as decommissioning_parameters
from pvharness.modules.inspection_test_plan import parameters as itp_parameters
from pvharness.modules.inspection_test_plan.module import InspectionTestPlanModule

ACTIVITY = dict(stage="DC", activity="Polarity", criterion="Correct", reference="R", point="H", applies_to="strings",
                record="Record", source="contract")
STREAMS = [dict(stream=k, destination="Recycler", recovery_pct=80, source="contract")
           for k in ("modules", "inverters", "cables")]
CABLES = [{"section": "6 mm²", "length_m": 100}, {"section": "16 mm²", "length_m": 10}]


class InspectionTestPlanTest(unittest.TestCase):
    def test_each_activity_is_repeated_over_its_scope_and_hold_points_are_counted(self):
        p = itp_parameters.parse({"activities": [ACTIVITY, {**ACTIVITY, "point": "W", "applies_to": "system"}]})
        module = InspectionTestPlanModule.__new__(InspectionTestPlanModule)
        rows = module.compute(p, {"layout.module_count": 10, "inverter.units": 1, "dc.strings": [{}, {}, {}]})
        self.assertEqual([n for _, n in rows], [3, 1])
        self.assertEqual(module.outputs(p, rows)[1].value, 3)

    def test_points_scopes_and_sources_are_checked(self):
        for change in ({"point": "X"}, {"applies_to": "cables"}, {"source": ""}):
            with self.subTest(change=change), self.assertRaises(ParameterError):
                itp_parameters.parse({"activities": [{**ACTIVITY, **change}]})
        with self.assertRaises(ParameterError):
            itp_parameters.parse({"activities": []})


class DecommissioningPlanTest(unittest.TestCase):
    def test_masses_and_recovery_by_hand(self):
        p = decommissioning_parameters.parse({"streams": STREAMS, "cable_kg_per_m": {"6 mm²": 0.1, "16 mm²": 0.2},
                                              "cable_source": "catalogue"})
        plan = decommissioning.run(p, 10, {"weight_kg": 20}, {"weight_kg": 50}, 2, CABLES)
        self.assertEqual([l.mass_kg for l in plan.lines], [200, 100, 12])
        self.assertAlmostEqual(plan.recovered_kg, 312 * 0.8)
        self.assertTrue(plan.complete)

    def test_a_cable_section_without_mass_stays_open(self):
        p = decommissioning_parameters.parse({"streams": STREAMS, "cable_kg_per_m": {"6 mm²": 0.1},
                                              "cable_source": "catalogue"})
        plan = decommissioning.run(p, 10, {"weight_kg": 20}, {"weight_kg": 50}, 2, CABLES)
        self.assertEqual(plan.unknown_sections, ("16 mm²",))
        self.assertIsNone(plan.lines[2].mass_kg)
        self.assertFalse(plan.complete)
        self.assertEqual(plan.mass_kg, 300)

    def test_one_stream_each_and_masses_with_their_source(self):
        for raw in ({"streams": STREAMS[:2]}, {"streams": STREAMS, "cable_kg_per_m": {"6 mm²": 0.1}},
                    {"streams": STREAMS, "cable_kg_per_m": {"6 mm²": -1}, "cable_source": "x"}):
            with self.subTest(raw=raw), self.assertRaises(ParameterError):
                decommissioning_parameters.parse(raw)


if __name__ == "__main__":
    unittest.main()
