"""Carbon footprint and carbon payback (CHG-268)."""
import unittest

from pvharness.core.errors import ParameterError
from pvharness.modules.carbon_footprint import domain, parameters

PARTS = {"parts": [{"item": "Modules", "per": "kwp", "kg_co2e": 500, "source": "EPD"},
                   {"item": "Inverters", "per": "inverters", "kg_co2e": 250, "source": "EPD"}]}
COUNTS = dict(kwp=100.0, modules=200, inverters=2, system=1)


class CarbonFootprintTest(unittest.TestCase):
    def test_embodied_emissions_and_payback_by_hand(self):
        study = domain.run(parameters.parse(PARTS), COUNTS, 1_000_000, 0, 10, 0.5)
        self.assertAlmostEqual(study.embodied_t, 50.5)
        self.assertAlmostEqual(study.per_kwp_kg, 505)
        self.assertAlmostEqual(study.avoided_first_year_t, 50)  # 100 MWh a year at 0.5 kg/kWh
        self.assertAlmostEqual(study.payback_years, 1.01)
        self.assertAlmostEqual(study.intensity_g_kwh, 50.5)

    def test_degradation_shares_out_the_lifetime_energy(self):
        energy = domain.yearly_energy(300, 50, 2)
        self.assertAlmostEqual(sum(energy), 300)
        self.assertAlmostEqual(energy[0], 200)

    def test_without_grid_factor_the_balance_stays_open(self):
        study = domain.run(parameters.parse(PARTS), COUNTS, 1_000_000, 0.5, 25, None)
        self.assertIsNone(study.payback_years)
        self.assertIsNone(study.avoided_lifetime_t)

    def test_no_payback_within_the_service_life(self):
        self.assertIsNone(domain.payback(100, [10, 10]))

    def test_basis_and_source_are_checked(self):
        for change in ({"per": "metres"}, {"source": ""}, {"kg_co2e": -1}):
            raw = {"parts": [{**PARTS["parts"][0], **change}]}
            with self.subTest(change=change), self.assertRaises(ParameterError):
                parameters.parse(raw)


if __name__ == "__main__":
    unittest.main()
