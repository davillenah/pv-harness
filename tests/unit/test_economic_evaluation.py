import unittest

from pvharness.core.errors import ParameterError
from pvharness.modules.economic_evaluation import domain, parameters
from tests.support import raw_inputs

PLANT = domain.Plant(66.0, 96000.0, 1.0, 0.4, 25)


def loaded(**money):
    raw = raw_inputs("economic-evaluation")
    raw["money"].update(dict(capex=60000, opex_annual=800, tariff=0.12, discount_rate=0.08), **money)
    return parameters.parse(raw)


class EconomicTest(unittest.TestCase):
    def test_unknown_money_leaves_indicators_undefined(self):
        p = parameters.parse(raw_inputs("economic-evaluation"))
        self.assertIn("capex", p.missing)
        self.assertIsNone(domain.run(p, PLANT).indicators)

    def test_internal_rate_cancels_the_present_value(self):
        flows = [-100, 60, 60]
        self.assertAlmostEqual(domain.present_value(domain.internal_rate(flows), flows), 0, places=6)

    def test_never_recovering_investment_has_no_payback(self):
        indicators = domain.run(loaded(capex=10_000_000), PLANT).indicators
        self.assertIsNone(indicators.payback_years)
        self.assertLess(indicators.npv, 0)

    def test_higher_tariff_improves_the_value(self):
        low = domain.run(loaded(), PLANT).indicators
        high = domain.run(loaded(tariff=0.2), PLANT).indicators
        self.assertGreater(high.npv, low.npv)
        self.assertAlmostEqual(high.lcoe, low.lcoe)

    def test_unknown_key_is_rejected(self):
        with self.assertRaises(ParameterError):
            loaded(capex_typo=1)


if __name__ == "__main__":
    unittest.main()
