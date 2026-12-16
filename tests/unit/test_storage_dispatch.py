"""Grid-connected battery dispatch: energy balance, efficiency and limits of the battery."""
import unittest

from pvharness.core.errors import ParameterError
from pvharness.modules.storage_dispatch import domain, parameters

PV = [0.0] * 8 + [10.0] * 8 + [0.0] * 8
LOAD = [4.0] * 24


def battery(**changes):
    data = dict(usable_kwh=20, power_kw=5, round_trip_pct=81, source="s")
    data.update(changes)
    return parameters.parse(dict(battery=data))


def study(p):
    return domain.run(p, dict(days=[30], pv_kw=[PV], load_kw=LOAD))


class StorageDispatchTest(unittest.TestCase):
    def test_every_kwh_is_accounted_for(self):
        b = study(battery()).with_battery
        self.assertAlmostEqual(b.direct_kwh + b.charged_kwh + b.export_kwh, b.pv_kwh)
        self.assertAlmostEqual(b.direct_kwh + b.discharged_kwh + b.import_kwh, b.load_kwh)
        self.assertAlmostEqual(b.discharged_kwh, b.charged_kwh * 0.81)

    def test_the_power_and_the_energy_limit_the_battery(self):
        sums = domain.steady_day(PV, LOAD, battery(usable_kwh=1000))
        self.assertAlmostEqual(sums[1], 5 * 8)  # charge limited to 5 kW over the 8 sunny hours
        small = domain.steady_day(PV, LOAD, battery(usable_kwh=9, power_kw=100))
        self.assertAlmostEqual(small[2], 9 * 0.9)  # the stored energy, less the discharge efficiency

    def test_self_consumption_and_autarky_rise_with_the_battery(self):
        s = study(battery())
        self.assertGreater(s.self_consumption_with, s.self_consumption_without)
        self.assertGreater(s.autarky_with, s.autarky_without)
        self.assertAlmostEqual(s.cycles, s.with_battery.discharged_kwh / 20)

    def test_the_battery_data_need_a_source(self):
        with self.assertRaises(ParameterError):
            battery(source=" ")
