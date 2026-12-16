"""Grid connection study: network impedance, short-circuit ratio and voltage rise."""
import copy
import math
import unittest

from pvharness.core.errors import ParameterError
from pvharness.modules.grid_connection import domain, parameters

RAW = dict(network=dict(short_circuit_ka=10, x_over_r=2, source="s"),
           operation=dict(power_factor=0.9, reactive_mode="absorbing"),
           limits=dict(voltage_rise_pct=2, min_short_circuit_ratio=20, source="s"))


def raw(section=None, **values):
    data = copy.deepcopy(RAW)
    if section:
        data[section].update(values)
    return data


class GridConnectionTest(unittest.TestCase):
    def test_network_impedance_from_the_short_circuit_current(self):
        power, r, x = domain.network(400, 10, 2)
        self.assertAlmostEqual(power, math.sqrt(3) * 400 * 10e3 / 1e6)
        self.assertAlmostEqual(math.hypot(r, x), 400 ** 2 / (power * 1e6))
        self.assertAlmostEqual(x / r, 2)

    def test_absorbing_reactive_power_lowers_the_rise(self):
        p = parameters.parse(RAW)
        absorbing = domain.run(p, 400, 100, None)
        injecting = domain.run(parameters.parse(raw("operation", reactive_mode="injecting")), 400, 100, None)
        self.assertLess(absorbing.rise_pct, injecting.rise_pct)
        q = 100 * math.tan(math.acos(0.9))
        expected = 100 * (absorbing.resistance_ohm * 100 - absorbing.reactance_ohm * q) * 1e3 / 400 ** 2
        self.assertAlmostEqual(absorbing.rise_pct, expected)

    def test_the_export_limit_sets_the_power_and_the_ratio_uses_the_rating(self):
        study = domain.run(parameters.parse(RAW), 400, 100, 40)
        self.assertEqual((study.export_kw, study.rated_kw), (40, 100))
        self.assertAlmostEqual(study.ratio, study.short_circuit_mva * 1e3 / 100)
        self.assertTrue(study.ratio_ok)
        weak = domain.run(parameters.parse(raw("network", short_circuit_ka=1)), 400, 100, None)
        self.assertFalse(weak.ratio_ok)

    def test_unity_power_factor_has_no_reactive_power(self):
        self.assertEqual(domain.reactive(50, 1.0, "absorbing"), 0.0)

    def test_sources_and_modes_are_required(self):
        for bad in (raw("network", source=""), raw("limits", source=" "), raw("operation", reactive_mode="x")):
            with self.subTest(bad=bad), self.assertRaises(ParameterError):
                parameters.parse(bad)
