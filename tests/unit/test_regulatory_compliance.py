import unittest

from pvharness.core.errors import ParameterError
from pvharness.modules.regulatory_compliance import domain, parameters
from tests.support import raw_inputs

GOOD_DC = dict(voltages_ok=True, currents_ok=True, drop_ok=True, ampacity_ok=True)


def evidence(dc=GOOD_DC, coordinated=True, wind=False, certificates="declared"):
    return domain.Evidence(dc, {"coordinated": coordinated}, wind,
                           {"iec61215": certificates, "iec61730": certificates})


class ComplianceTest(unittest.TestCase):
    def setUp(self):
        self.p = parameters.parse(raw_inputs("regulatory-compliance"))

    def test_counts_cover_every_requirement(self):
        study = domain.run(self.p, evidence())
        self.assertEqual(sum(study.counts.values()), len(study.rows))

    def test_failed_design_check_is_reported(self):
        study = domain.run(self.p, evidence(coordinated=False))
        self.assertEqual(study.counts["fail"], 1)

    def test_wind_capacity_moves_a_requirement_to_pass(self):
        before = domain.run(self.p, evidence(wind=False)).counts["pass"]
        self.assertEqual(domain.run(self.p, evidence(wind=True)).counts["pass"], before + 1)

    def test_declared_certificates_stay_pending(self):
        pending = domain.run(self.p, evidence()).counts["pending"]
        verified = domain.run(self.p, evidence(certificates="verified")).counts["pending"]
        self.assertEqual(verified, pending - 1)

    def test_unknown_check_is_rejected(self):
        raw = raw_inputs("regulatory-compliance")
        raw["matrix"]["electrical"][3]["check"] = "nothing"
        with self.assertRaises(ParameterError):
            parameters.parse(raw)


if __name__ == "__main__":
    unittest.main()
