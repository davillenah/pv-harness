import dataclasses
import math
import unittest

from pvharness.core.errors import ParameterError, SelectionError
from pvharness.modules.wind_action import domain, parameters, tilt_policy
from pvharness.modules.wind_action.module import Results, WindActionModule
from tests.support import raw_inputs


def parse(**policy):
    raw = raw_inputs("wind-action")
    raw["tilt_policy"].update(policy)
    return parameters.parse(raw)


def study_of(p, a):
    return domain.run(p, a, 134.0)


def array(tilt=10.0, rear=2400, front=5400):
    return domain.Array(tilt, 114, 294.5, 2.278, 2.2434, 1.154, 2.583252, 27.5, rear, front)


class WindTest(unittest.TestCase):
    def test_velocity_pressure_is_the_strength_level_expression(self):
        p = parse()
        study = study_of(p, array())
        c = p.climate
        expected = (0.613 * study.kz * c.topography * c.directionality
                    * math.exp(-c.altitude_decay * c.ground_altitude_m) * c.speed_m_s ** 2)
        self.assertAlmostEqual(study.qh_n_m2, expected, places=6)
        self.assertAlmostEqual(study.qh_n_m2, 1435, delta=2)

    def test_module_pressures_are_the_service_equivalent(self):
        p = parse()
        study = study_of(p, array())
        edge = study.zones["B"]
        self.assertAlmostEqual(-edge.envelope_kpa,
                               -min(edge.cmin0, edge.cmin1) * study.qh_n_m2 * p.climate.gust / 1000
                               / p.climate.service_divisor)

    def test_edge_suction_exceeds_the_module_capacity(self):
        capacity = study_of(parse(), array()).capacity
        self.assertEqual((capacity.interior_ok, capacity.edge_ok, capacity.front_ok), (True, False, True))

    def test_unknown_test_load_is_not_a_pass(self):
        capacity = study_of(parse(), array(rear=None)).capacity
        self.assertIsNone(capacity.edge_ok)
        self.assertFalse(capacity.all_ok)

    def test_global_coefficients_envelope_both_halves_and_flows(self):
        cases = dict(g0_clear_A=(-0.6, -1.0), g0_obstructed_A=(-1.0, -1.6), g180_clear_A=(1.0, 1.4))
        self.assertEqual(domain.global_coefficients(cases), (1.2, -0.8, -1.3))

    def test_flat_roofs_use_the_flattest_row_without_interpolation(self):
        p = parse()
        self.assertEqual(domain.global_cases(p, 5.0), p.global_cases[0.0])
        self.assertNotEqual(domain.global_cases(p, 10.0), p.global_cases[0.0])
        with self.assertRaises(SelectionError):
            domain.global_cases(p, 60)

    def test_unequal_halves_give_an_overturning_moment(self):
        study = study_of(parse(), array())
        name, windward, leeward = study.moment_case
        self.assertGreater(study.overturning_knm_m, 0)
        self.assertNotAlmostEqual(windward, leeward)

    def test_a_geometry_outside_the_figures_is_declared(self):
        study = study_of(parse(), array())
        self.assertFalse(study.validity.inside)
        self.assertGreater(study.validity.height_ratio, 1.0)
        self.assertAlmostEqual(study.validity.zone_width_m, 1.0)

    def test_only_a_stated_acceptance_clears_the_range_matter(self):
        raw = raw_inputs("wind-action")
        module = WindActionModule.__new__(WindActionModule)
        for acceptance, expected in (("", 1), ("accepted by the professional in charge", 0)):
            raw["figure_limits"]["range_acceptance"] = acceptance
            p = parameters.parse(raw)
            results = Results(None, study_of(p, array()))
            self.assertEqual(len(module.blockers(p, results)), expected)

    def test_height_outside_the_table(self):
        p = dataclasses.replace(parse(), structure_height_m=20)
        with self.assertRaisesRegex(SelectionError, "height"):
            study_of(p, array())

    def test_incomplete_coefficients(self):
        raw = raw_inputs("wind-action")
        del raw["coefficients"]["local"]["15"]["C"]
        with self.assertRaises(ParameterError):
            parameters.parse(raw)


class TiltPolicyTest(unittest.TestCase):
    def propose(self, p, a, optimum=30.0):
        return tilt_policy.proposals(p, a, study_of(p, a).qh_n_m2, optimum)

    def test_nothing_changes_while_the_structure_limit_is_unknown(self):
        self.assertEqual(self.propose(parse(), array(rear=9000)), [])

    def test_strong_module_and_structure_move_the_tilt_towards_the_optimum(self):
        proposal, = self.propose(parse(max_structure_uplift_kn=1000), array(rear=9000, front=9000))
        self.assertEqual((proposal.module, proposal.path, proposal.value), ("solar-resource", "array.tilt", 30.0))

    def test_structure_limit_restricts_the_tilt(self):
        proposal, = self.propose(parse(max_structure_uplift_kn=290), array(tilt=5.0, rear=9000, front=9000))
        self.assertEqual(proposal.value, 7.5)

    def test_no_proposal_when_nothing_is_admissible(self):
        self.assertEqual(self.propose(parse(max_structure_uplift_kn=1000), array(rear=1000)), [])

    def test_settled_design_is_left_alone(self):
        self.assertEqual(self.propose(parse(max_structure_uplift_kn=1000), array(30.0, 9000, 9000)), [])


if __name__ == "__main__":
    unittest.main()
