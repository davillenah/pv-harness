import copy
import math
import unittest
from dataclasses import replace
from pathlib import Path

from pvharness.core.errors import ParameterError
from pvharness.knowledge import cable_tables
from pvharness.modules.electrical_design.ac import domain, parameters
from pvharness.core.storage import read_json

EXAMPLE = Path(__file__).resolve().parents[2] / "examples" / "ground-mounted" / ".pvharness" / "inputs" / "electrical-design.json"

SOURCE = domain.Source(2, 45.5, 50, 400, 50)
FAULT = {"available_ka": 4.5, "available_source": "utility letter", "breaking_capacity_ka": 10.0,
         "clearing_time_s": 0.02, "conductor_material": "copper", "insulation": "XLPE"}


def parsed(fault=FAULT, **ac):
    raw = copy.deepcopy(read_json(EXAMPLE)["ac"])
    raw.pop("fault", None)
    if fault is not None:
        raw["fault"] = dict(fault)
    raw.update(ac)
    return replace(parameters.parse(raw), tables=cable_tables.load_feeder())


class FaultCheckTest(unittest.TestCase):
    def study(self, p):
        return domain.fault_study(p, SOURCE, domain.run(p, SOURCE).cable)

    def test_total_current_adds_every_inverter_to_the_network(self):
        p = parsed()
        found = self.study(p)
        inverters = 2 * p.protection.inverter_fault_factor * 45.5 / 1000
        self.assertAlmostEqual(found.inverters_ka, inverters)
        self.assertAlmostEqual(found.total_ka, 4.5 + inverters)
        self.assertEqual(found.network_basis, "utility")

    def test_thermal_withstand_without_current_limitation(self):
        found = self.study(parsed())
        self.assertAlmostEqual(found.let_through_a2s, (found.total_ka * 1000) ** 2 * 0.02)
        self.assertAlmostEqual(found.min_section_mm2, math.sqrt(found.let_through_a2s) / found.k)
        self.assertAlmostEqual(found.k, 143, delta=0.6)

    def test_a_declared_let_through_energy_replaces_ik2t(self):
        found = self.study(parsed({**FAULT, "let_through_a2s": 1.0e5}))
        self.assertEqual(found.let_through_a2s, 1.0e5)

    def test_the_head_breaker_also_limits_the_breaking_check(self):
        p = parsed()
        head = p.protection.short_circuit_ka
        self.assertEqual(self.study(parsed({**FAULT, "available_ka": head + 1})).breaking_ok, False)
        self.assertEqual(self.study(parsed({**FAULT, "available_ka": head * 0.5})).breaking_ok, True)

    def test_a_small_section_fails_the_thermal_check(self):
        found = self.study(parsed({**FAULT, "clearing_time_s": 5}))
        self.assertFalse(found.thermal_ok)

    def test_without_the_network_contribution_the_check_stays_open(self):
        self.assertIsNone(self.study(parsed({k: v for k, v in FAULT.items() if not k.startswith("available")})))
        self.assertIsNone(self.study(parsed(None)))

    def test_the_transformer_bound_is_used_when_its_factors_are_declared(self):
        fault = {k: v for k, v in FAULT.items() if not k.startswith("available")}
        p = parsed(fault, supply_transformers=[{"rated_kva": 500, "impedance_pct": 4}], fault_voltage_factor=1.05,
                   transformer_impedance_tolerance_pct=10)
        found = self.study(p)
        self.assertEqual(found.network_basis, "transformers")
        self.assertAlmostEqual(found.network_ka, domain.fault_bound_ka(p.supply_transformers, 400, None, 1.05, 10))

    def test_invalid_data_are_refused(self):
        for bad in ({"conductor_material": "gold"}, {"insulation": "paper"}, {"clearing_time_s": 6},
                    {"available_source": ""}):
            with self.subTest(bad=bad), self.assertRaises(ParameterError):
                parsed({**FAULT, **bad})


if __name__ == "__main__":
    unittest.main()
