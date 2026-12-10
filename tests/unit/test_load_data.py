import unittest

from pvharness.core.errors import ParameterError
from pvharness.modules.electrical_design.ac import domain as ac_domain
from pvharness.modules.electrical_design.ac import parameters as ac_parameters
from pvharness.modules.economic_evaluation import domain as money_domain
from pvharness.modules.economic_evaluation import parameters as money_parameters
from pvharness.modules.economic_evaluation.presenter import Presenter as MoneyPresenter
from pvharness.modules.design_basis import parameters as basis_parameters
from pvharness.modules.energy_yield.production import domain as sizing_domain
from pvharness.modules.energy_yield.production import parameters as sizing_parameters
from tests.support import raw_inputs, raw_part


class LoadSupplyTest(unittest.TestCase):
    def current(self, **load):
        source = ac_domain.Source(2, 40.0, 48.0, 400, 100.0, 3, **load)
        return ac_domain.run(ac_parameters.parse(raw_part("ac")), source).load_current_a

    def test_efficiency_and_power_factor_raise_the_supply_current(self):
        base = self.current()
        self.assertAlmostEqual(self.current(load_efficiency=0.8, load_power_factor=0.9), base / 0.72)

    def test_load_may_declare_its_efficiency(self):
        raw = raw_inputs("design-basis")
        raw["load"] = dict(name="x", short_name="x", power_kw=10, efficiency=0.9)
        load = basis_parameters.parse(raw).load
        self.assertEqual((load.efficiency, load.power_factor), (0.9, None))

    def test_impossible_efficiency_is_rejected(self):
        raw = raw_inputs("design-basis")
        raw["load"].update(efficiency=1.4)
        with self.assertRaises(ParameterError):
            basis_parameters.parse(raw)


class DemandCoverageTest(unittest.TestCase):
    def test_coverage_is_an_upper_bound_at_the_supply(self):
        demand = sizing_parameters.Demand(1000, 10, 20)
        found = sizing_domain.coverage(demand, 0.8, 5000)
        self.assertAlmostEqual(found.demand_low_kwh, 12500)
        self.assertAlmostEqual(found.low_pct, 20)
        self.assertAlmostEqual(found.high_pct, 40)

    def test_coverage_never_exceeds_the_demand(self):
        self.assertEqual(sizing_domain.coverage(sizing_parameters.Demand(10, 1, 1), 1.0, 500).high_pct, 100)

    def test_demand_is_optional_and_its_range_is_ordered(self):
        raw = raw_part("production", "energy-yield")
        raw["use"].pop("demand", None)
        self.assertIsNone(sizing_parameters.parse(raw).use.demand)
        raw["use"]["demand"] = dict(hours_per_year=100, consumption_low_kw=5, consumption_high_kw=4)
        with self.assertRaises(ParameterError):
            sizing_parameters.parse(raw)


class KnownTariffTest(unittest.TestCase):
    def conclusion(self, tariff):
        raw = raw_inputs("economic-evaluation")
        raw["money"].update(capex=None, tariff=tariff)
        raw["output_text"]["tariff_known"] = "worth {value} at {tariff}"
        p = money_parameters.parse(raw)
        plant = money_domain.Plant(10.0, 10000.0, 1.0, 0.4, 25)
        return MoneyPresenter(p, plant, money_domain.run(p, plant)).markers()["CONCLUSION"]

    def test_a_known_tariff_values_the_first_year(self):
        self.assertIn("worth", self.conclusion(0.5))

    def test_without_tariff_nothing_is_valued(self):
        self.assertNotIn("worth", self.conclusion(None))


if __name__ == "__main__":
    unittest.main()
