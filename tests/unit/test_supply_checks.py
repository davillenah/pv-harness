import math
import tempfile
import unittest
from pathlib import Path

from pvharness.core import scaffold
from pvharness.core.council import brief
from pvharness.core.errors import ParameterError
from pvharness.core.project import home
from pvharness.modules.electrical_design.ac import checks, domain
from pvharness.modules.electrical_design.ac.parameters import SupplyCable, Transformer
from pvharness.modules.design_basis import parameters as basis_parameters
from tests.support import ROOT

EXAMPLE = ROOT / "examples" / "residential-pitched-roof" / ".pvharness" / "inputs" / "design-basis.json"


class Protection:
    short_circuit_ka = 6.0


class Parameters:
    protection = Protection()
    nominal_voltage_v = 400
    supply_cable = None
    fault_voltage_factor = 1.0
    impedance_tolerance_pct = 0.0

    def __init__(self, *transformers):
        self.supply_transformers = transformers


class Context:
    def __init__(self, load=None, phases=3):
        self.source = domain.Source(1, 10, 12, 400, 5, phases)
        self.load = load or {}
        self.connection, self.grid = "zero-export", {}


class SupplyChecksTest(unittest.TestCase):
    def test_the_fault_bound_follows_the_transformer(self):
        found = domain.fault_bound_ka([Transformer(400, 4)], 400)
        self.assertAlmostEqual(found, 400 / (math.sqrt(3) * 400 * 0.04), places=6)

    def test_a_cable_lowers_the_bound(self):
        transformers = [Transformer(400, 4)]
        long_cable = SupplyCable(200, 0.2, 0.08)
        self.assertLess(domain.fault_bound_ka(transformers, 400, long_cable), domain.fault_bound_ka(transformers, 400))
        self.assertAlmostEqual(domain.fault_bound_ka(transformers, 400, SupplyCable(0, 0.2, 0.08)),
                               domain.fault_bound_ka(transformers, 400))

    def test_a_bound_above_the_assumption_is_an_open_matter(self):
        self.assertEqual(len(checks.open_matters(Parameters(Transformer(630, 4)), Context())), 1)
        self.assertEqual(checks.open_matters(Parameters(Transformer(50, 4)), Context()), [])

    def test_nothing_declared_changes_nothing(self):
        self.assertEqual(checks.open_matters(Parameters(), Context()), [])

    def test_other_phases_have_no_fault_method(self):
        self.assertEqual(len(checks.open_matters(Parameters(Transformer(50, 4)), Context(phases=1))), 1)

    def test_a_site_voltage_outside_the_load_range_is_stated(self):
        inside, outside = dict(voltage_range_v=[380, 420]), dict(voltage_range_v=[440, 480])
        self.assertEqual(checks.open_matters(Parameters(), Context(inside)), [])
        self.assertEqual(len(checks.open_matters(Parameters(), Context(outside))), 1)

    def test_a_reversed_range_is_rejected(self):
        import json
        raw = json.loads(EXAMPLE.read_text(encoding="utf-8"))
        raw["load"]["voltage_range_v"] = [250, 200]
        with self.assertRaises(ParameterError):
            basis_parameters.parse(raw)


class BriefAndBlankProjectTest(unittest.TestCase):
    def test_the_brief_carries_text_results_but_not_the_site(self):
        outputs = [dict(name="layout.orientation", value="portrait"), dict(name="grid.country", value="XX"),
                   dict(name="load.profile", value=dict(short_name="pump", power_kw=1))]
        content = brief("on-grid", 1, dict(blockers={}), dict(modules=[dict(outputs=outputs)]), [], [])
        self.assertIn("layout.orientation: portrait", content)
        self.assertIn("load.profile.short_name: pump", content)
        self.assertNotIn("grid.country", content)

    def test_a_blank_project_asks_for_the_installation(self):
        with tempfile.TemporaryDirectory() as temp:
            target = Path(temp) / "blank"
            scaffold.from_schemas(target, ROOT / "schemas" / "inputs", ("solar-resource",))
            self.assertIn("project.installation.mounting", (home(target) / "pending-data.md").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
