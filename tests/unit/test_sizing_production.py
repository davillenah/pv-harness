import unittest
from pathlib import Path

import numpy as np

from pvharness.core.errors import ParameterError
from pvharness.modules.energy_yield.production import domain, parameters
from pvharness.core.storage import read_json
from tests.support import raw_inputs, raw_part

EXAMPLE = Path(__file__).resolve().parents[2] / "examples" / "ground-mounted" / ".pvharness" / "inputs" / "energy-yield.json"

MONTH = {"HT": 5.0, "N": 12.0, "days": 30, "ta": 18.0}


def system(**changes):
    values = dict(months=(MONTH,) * 12, poa_daily=5.0, kwp=66.12, g_pmax_pct=-0.3, nmot_c=43,
                  obstacle_loss_pct=1.7, incidence_loss_pct=1.7, dc_loss_pct=0.7, ac_loss_pct=0.4,
                  inverter_efficiency=0.97, ac_kw=60, clipping_pct=0.0, clipping_boost_pct=0.0, peak_dc_kw=49,
                  peak_dc_boost_kw=56)
    values.update(changes)
    return domain.System(**values)


class SizingTest(unittest.TestCase):
    def setUp(self):
        self.p = parameters.parse(raw_part("production", "energy-yield"))

    def test_months_add_up_to_the_year(self):
        study = domain.run(self.p, system())
        self.assertAlmostEqual(sum(study.energy_months), study.energy)
        self.assertAlmostEqual(study.pr, study.energy / (66.12 * 5.0 * 365))

    def test_higher_exceedance_means_less_energy(self):
        values = list(domain.run(self.p, system()).exceedance.values())
        self.assertEqual(values, sorted(values, reverse=True))

    def test_warmer_module_loses_more(self):
        cool = domain.run(self.p, system(nmot_c=43)).energy
        self.assertLess(domain.run(self.p, system(nmot_c=48)).energy, cool)

    def test_a_window_covering_the_day_uses_everything(self):
        study = domain.run(self.p, system())
        self.assertAlmostEqual(study.self_use[24], 1.0)
        self.assertLess(study.self_use[2], study.self_use[8])

    def test_report_years_must_be_inside_the_life(self):
        raw = raw_part("production", "energy-yield")
        raw["degradation"]["report_years"] = [99]
        with self.assertRaises(ParameterError):
            parameters.parse(raw)


class ThermalWeightingTest(unittest.TestCase):
    """The thermal loss is weighted by the irradiance of every hour, not taken at the mean irradiance of the day."""

    def setUp(self):
        self.p = parameters.parse(read_json(EXAMPLE)["production"])
        self.system = system()

    def test_the_default_operating_factor_leaves_the_hourly_irradiance_as_it_is(self):
        raw = read_json(EXAMPLE)["production"]
        raw["thermal"].pop("operating_irradiance_factor", None)
        self.assertEqual(parameters.parse(raw).thermal.operating_irradiance_factor, 1.0)

    def test_a_peaked_day_loses_more_than_a_flat_day_with_the_same_irradiation(self):
        flat = np.full(10, MONTH["HT"] * 1000 / 10)
        peaked = np.array([0, 0, 100, 400, 1000, 1000, 400, 100, 0, 0], dtype=float)
        peaked *= MONTH["HT"] * 1000 / peaked.sum()
        thermal = self.p.thermal
        self.assertGreater(domain.thermal_loss(MONTH, self.system, thermal, peaked),
                           domain.thermal_loss(MONTH, self.system, thermal, flat))

    def test_the_loss_follows_the_formula_for_one_hour(self):
        month = dict(MONTH, ta=20.0)
        thermal = self.p.thermal
        cell = 20.0 + thermal.day_temperature_rise_k + (43 - 20) / 800 * 800.0
        self.assertAlmostEqual(domain.thermal_loss(month, self.system, thermal, [800.0]), 0.003 * (cell - 25))

    def test_a_cell_below_the_reference_temperature_gains_nothing(self):
        cold = dict(MONTH, ta=-10.0)
        self.assertEqual(domain.thermal_loss(cold, self.system, self.p.thermal, [100.0]), 0.0)

    def test_without_a_profile_the_day_is_sinusoidal_and_carries_the_irradiation(self):
        profile = domain.day_profile(MONTH)
        step = MONTH["N"] / domain.SINUSOID_STEPS
        self.assertAlmostEqual(float(profile.sum()) * step / 1000, MONTH["HT"], places=3)

    def test_the_study_uses_the_profiles_when_the_system_has_them(self):
        peaked = tuple(np.array([0, 100, 1000, 100, 0], dtype=float) * MONTH["HT"] * 1000 / 1200 for _ in range(12))
        base, given = domain.run(self.p, self.system), domain.run(self.p, system(profiles=peaked))
        self.assertNotEqual(base.thermal, given.thermal)


if __name__ == "__main__":
    unittest.main()
