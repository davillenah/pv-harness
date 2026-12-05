import unittest

from pvharness.core.errors import ParameterError
from pvharness.modules.sizing_production import domain, parameters
from tests.support import raw_inputs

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
        self.p = parameters.parse(raw_inputs("sizing-production"))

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
        raw = raw_inputs("sizing-production")
        raw["degradation"]["report_years"] = [99]
        with self.assertRaises(ParameterError):
            parameters.parse(raw)


if __name__ == "__main__":
    unittest.main()
