import dataclasses
import unittest

from pvharness.core.errors import ParameterError, SelectionError
from pvharness.modules.wind_action import domain, parameters, tilt_policy
from tests.support import raw_inputs


def parse(**policy):
    raw = raw_inputs("wind-action")
    raw["tilt_policy"].update(policy)
    return parameters.parse(raw)


def array(tilt=10.0, rear=2400, front=5400):
    return domain.Array(tilt, 114, 294.5, 2.278, 2.2434, 1.154, 2.583252, 27.5, rear, front)


class WindTest(unittest.TestCase):
    def test_velocity_pressure(self):
        study = domain.run(parse(), array())
        self.assertAlmostEqual(study.kz, 0.9133, places=3)
        self.assertAlmostEqual(study.qh_n_m2, 963.7, places=0)

    def test_edge_suction_exceeds_the_module_capacity(self):
        capacity = domain.run(parse(), array()).capacity
        self.assertEqual((capacity.interior_ok, capacity.edge_ok, capacity.front_ok), (True, False, True))

    def test_unknown_test_load_is_not_a_pass(self):
        capacity = domain.run(parse(), array(rear=None)).capacity
        self.assertIsNone(capacity.edge_ok)
        self.assertFalse(capacity.all_ok)

    def test_horizontal_force_uses_the_governing_case(self):
        study = domain.run(parse(), array())
        self.assertAlmostEqual(study.horizontal_kn, study.uplift_kn * 0.173648, places=2)
        self.assertGreater(study.uplift_kn, study.downforce_kn)

    def test_coefficients_are_interpolated(self):
        table = parse().coefficients
        self.assertAlmostEqual(domain.coefficients_at(table, 7.5)["G"][0], 0.45)
        with self.assertRaises(SelectionError):
            domain.coefficients_at(table, 45)

    def test_height_outside_the_table(self):
        p = dataclasses.replace(parse(), structure_height_m=20)
        with self.assertRaisesRegex(SelectionError, "height"):
            domain.run(p, array())

    def test_incomplete_coefficients(self):
        raw = raw_inputs("wind-action")
        del raw["coefficients"]["10"]["C"]
        with self.assertRaises(ParameterError):
            parameters.parse(raw)


class TiltPolicyTest(unittest.TestCase):
    def propose(self, p, a, optimum=30.0):
        return tilt_policy.proposals(p, a, domain.run(p, a).qh_n_m2, optimum)

    def test_nothing_changes_while_the_structure_limit_is_unknown(self):
        self.assertEqual(self.propose(parse(), array(rear=9000)), [])

    def test_strong_module_and_structure_move_the_tilt_towards_the_optimum(self):
        proposal, = self.propose(parse(max_structure_uplift_kn=1000), array(rear=9000, front=9000))
        self.assertEqual((proposal.module, proposal.path, proposal.value), ("solar-resource", "array.tilt", 30.0))

    def test_structure_limit_restricts_the_tilt(self):
        proposal, = self.propose(parse(max_structure_uplift_kn=360), array(tilt=5.0, rear=9000, front=9000))
        self.assertEqual(proposal.value, 10.0)

    def test_no_proposal_when_nothing_is_admissible(self):
        self.assertEqual(self.propose(parse(max_structure_uplift_kn=1000), array(rear=1000)), [])

    def test_settled_design_is_left_alone(self):
        self.assertEqual(self.propose(parse(max_structure_uplift_kn=1000), array(30.0, 9000, 9000)), [])


if __name__ == "__main__":
    unittest.main()
