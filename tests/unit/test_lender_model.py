"""Lender model: sculpted debt sized on the P50 and P90 cash flows (CHG-264)."""
import unittest

from pvharness.core.errors import ParameterError
from pvharness.modules.lender_model import domain, parameters
from pvharness.modules.lender_model.module import LenderModelModule

MONEY = domain.Money(capex=75000, opex_annual=1200, tariff=0.08, tariff_escalation=0.0)
RAW = {"debt": {"interest_rate": 0.07, "tenor_years": 10, "target_dscr_p50": 1.35, "target_dscr_p90": 1.2,
                "max_gearing": 0.75, "source": "bank"}}


class LenderModelTest(unittest.TestCase):
    def test_the_service_meets_the_tighter_coverage_target_each_year(self):
        study = domain.run(parameters.Terms(0.07, 10, 1.35, 1.2, 1.0, "test"), MONEY, 150000, 135000, 1.0, 0.4)
        for year in study.years:
            self.assertGreaterEqual(year.dscr_p50, 1.35 - 1e-9)
            self.assertGreaterEqual(year.dscr_p90, 1.2 - 1e-9)
            self.assertAlmostEqual(min(year.dscr_p50 / 1.35, year.dscr_p90 / 1.2), 1.0)
        self.assertFalse(study.limited_by_gearing)
        self.assertAlmostEqual(study.debt, domain.present_value(0.07, [y.service for y in study.years]))

    def test_first_year_by_hand(self):
        study = domain.run(parameters.Terms(0.07, 10, 1.35, 1.2, 1.0, "test"), MONEY, 150000, 135000, 0.0, 0.0)
        first = study.years[0]
        self.assertAlmostEqual(first.cfads_p50, 150000 * 0.08 - 1200)  # 10 800
        self.assertAlmostEqual(first.cfads_p90, 135000 * 0.08 - 1200)  # 9 600
        self.assertAlmostEqual(first.service, min(9600 / 1.2, 10800 / 1.35))  # 8 000
        self.assertAlmostEqual(study.debt, 8000 * (1 - 1.07 ** -10) / 0.07, places=6)

    def test_the_gearing_caps_the_debt_and_raises_the_coverage(self):
        study = domain.run(parameters.Terms(0.07, 10, 1.35, 1.2, 0.5, "test"), MONEY, 150000, 135000, 0.0, 0.0)
        self.assertAlmostEqual(study.debt, 37500)
        self.assertTrue(study.limited_by_gearing)
        self.assertGreater(study.min_dscr("p90"), 1.2)

    def test_terms_need_their_source_and_a_p90_target_not_above_p50(self):
        self.assertEqual(parameters.parse(RAW).tenor_years, 10)
        for change in ({"source": ""}, {"target_dscr_p90": 1.5}):
            raw = {"debt": {**RAW["debt"], **change}}
            with self.subTest(change=change), self.assertRaises(ParameterError):
                parameters.parse(raw)

    def test_missing_economic_data_leave_the_model_pending(self):
        module = LenderModelModule.__new__(LenderModelModule)
        p = parameters.parse(RAW)
        results = module.compute(p, {"economics.money": {"capex": None, "opex_annual": 1000, "tariff": None},
                                     "production.annual": 1, "production.p90": 1,
                                     "production.degradation": {"first_year_pct": 0, "annual_pct": 0}})
        self.assertIsNone(results.study)
        self.assertEqual(len(module.blockers(p, results)), 1)
        self.assertEqual(module.outputs(p, results)[0].value, {"evaluated": False})


if __name__ == "__main__":
    unittest.main()
