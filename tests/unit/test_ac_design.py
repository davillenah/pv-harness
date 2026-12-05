import unittest

from pvharness.core.errors import SelectionError
from pvharness.modules.ac_design import domain, parameters
from tests.support import raw_inputs

SOURCE = domain.Source(2, 45.5, 50, 400, 240)


class AcDesignTest(unittest.TestCase):
    def setUp(self):
        self.p = parameters.parse(raw_inputs("ac-design"))

    def test_reference_feeder(self):
        study = domain.run(self.p, SOURCE)
        self.assertEqual((study.breaker_a, study.main_breaker_a, study.ct_primary_a), (63, 125, 500))
        self.assertTrue(study.coordinated and study.drop_ok)
        self.assertAlmostEqual(study.drop_pct, 0.477, places=3)

    def test_nominal_current_loses_less_than_maximum_current(self):
        study = domain.run(self.p, SOURCE)
        self.assertLess(study.loss_pct, study.drop_pct)

    def test_larger_inverter_is_reported_as_not_coordinated(self):
        self.assertFalse(domain.run(self.p, domain.Source(1, 75.8, 83.4, 400, 240)).coordinated)

    def test_load_beyond_the_transformer_list_fails(self):
        with self.assertRaises(SelectionError):
            domain.run(self.p, domain.Source(2, 45.5, 50, 400, 2000))


if __name__ == "__main__":
    unittest.main()
