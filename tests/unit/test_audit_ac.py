import math
import unittest
from collections import namedtuple

from pvharness.core.project import home
from pvharness.core.errors import ParameterError
from pvharness.modules.ac_design import domain
from pvharness.modules.earthing_protection import families as earthing

Transformer = namedtuple("Transformer", "rated_kva impedance_pct")
Cable = namedtuple("Cable", "length_m resistance_ohm_km reactance_ohm_km")


class EarthingAuditTest(unittest.TestCase):
    def test_tn_c_has_no_method(self):
        with self.assertRaises(ParameterError):
            earthing.family("TN-C")

    def test_tn_c_s_places_the_device_after_the_separation(self):
        values = dict(EARTHING="TN-C-S", RCD_MA="30", RCD_A="0.03", TOUCH_V="50", RA_MAX="-", SECTION="6")
        self.assertIn("PEN", earthing.markers("TN-C-S", values)["CLAUSE_EARTH_RCD"])


class FaultBoundAuditTest(unittest.TestCase):
    def test_voltage_factor_and_tolerance_raise_the_bound(self):
        nominal = domain.fault_bound_ka([Transformer(630, 4)], 400)
        self.assertAlmostEqual(domain.fault_bound_ka([Transformer(630, 4)], 400, None, 1.1, 10), nominal * 1.1 / 0.9)

    def test_the_bound_covers_any_angle_of_the_transformer_impedance(self):
        cable = Cable(50, 0.5, 0.08)
        bound = domain.fault_bound_ka([Transformer(630, 4)], 400, cable)
        z = 400 ** 2 / 630000 * 0.04
        for degrees in range(0, 91, 5):
            total = complex(z * math.cos(math.radians(degrees)) + 0.025, z * math.sin(math.radians(degrees)) + 0.004)
            self.assertGreaterEqual(bound * 1.000001, 400 / (math.sqrt(3) * abs(total)) / 1000)


class OutsideTtAuditTest(unittest.TestCase):
    def test_a_tn_project_publishes_no_earth_resistance_limit(self):
        import json
        import shutil
        import tempfile
        from pathlib import Path

        from pvharness.core.pipeline import Pipeline
        from pvharness.core.project import Project
        from pvharness.core.registry import Registry
        from tests.integration.test_examples import EXAMPLES, SyntheticTransport

        with tempfile.TemporaryDirectory() as temp:
            target = Path(temp) / "p"
            shutil.copytree(EXAMPLES / "ground-mounted", target, ignore=shutil.ignore_patterns("build", "cache"))
            file = home(target) / "inputs" / "earthing-protection.json"
            data = json.loads(file.read_text(encoding="utf-8"))
            data["earthing_system"] = "TN-S"
            file.write_text(json.dumps(data), encoding="utf-8")
            reports = Pipeline(Project.load(target), Registry.discover(), draw_figures=False,
                               transport=SyntheticTransport()).run()
        protection = next(r for r in reports if r.module_id == "earthing-protection")
        self.assertNotIn("earthing.max_resistance", protection.envelope.values())


class ExportMeteringAuditTest(unittest.TestCase):
    def test_the_example_that_exports_meters_the_inverter_current(self):
        import tempfile
        from tests.integration.test_examples import run
        with tempfile.TemporaryDirectory() as temp:
            _, reports = run("ground-mounted", "en", temp)
            values = {k: v for r in reports for k, v in r.envelope.values().items()}
        primary = float(values["ac.ct_ratio"].split("/")[0])
        self.assertGreaterEqual(primary, values["inverter.units"] * values["inverter.unit"]["iac_max_a"])


if __name__ == "__main__":
    unittest.main()
