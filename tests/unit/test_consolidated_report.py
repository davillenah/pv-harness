import unittest

from pvharness.core.errors import ParameterError
from pvharness.modules.consolidated_report import domain, parameters
from tests.support import raw_inputs


def evidence(wind=False, verified=False, economics=False, coordinated=True):
    state = "verified" if verified else "declared"
    return domain.Evidence(dict(voltages_ok=True, currents_ok=True, drop_ok=True, ampacity_ok=True),
                           {"coordinated": coordinated}, wind,
                           dict(iec61215=state, iec61730=state, datasheet=state), economics)


class ConsolidatedTest(unittest.TestCase):
    def setUp(self):
        self.p = parameters.parse(raw_inputs("consolidated-report"))

    def test_solved_conditions_close_their_pending_items(self):
        open_items = len(domain.run(self.p, evidence()).pending)
        closed = len(domain.run(self.p, evidence(wind=True, verified=True, economics=True)).pending)
        self.assertEqual(open_items - closed, 3)

    def test_failed_coordination_is_not_viable(self):
        self.assertFalse(domain.run(self.p, evidence(coordinated=False)).electrical_ok)

    def test_unknown_condition_is_rejected(self):
        raw = raw_inputs("consolidated-report")
        raw["pending"][0]["when"] = "nothing"
        with self.assertRaises(ParameterError):
            parameters.parse(raw)


if __name__ == "__main__":
    unittest.main()
