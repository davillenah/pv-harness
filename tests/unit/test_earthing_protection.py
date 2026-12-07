"""The earthing and protection against indirect contact is a memo of its own (FV-MC-08-P)."""
import unittest

from pvharness.core import language
from pvharness.core.errors import ParameterError
from pvharness.core.registry import Registry
from pvharness.modules.earthing_protection import domain, parameters
from pvharness.modules.earthing_protection.module import EarthingProtectionModule

RAW = {"earthing_system": "TT", "rcd_ma": 30, "touch_voltage_v": 50}


def outputs(raw):
    module = EarthingProtectionModule()
    p = module.parse(raw)
    return {o.name: o.value for o in module.outputs(p, module.compute(p, {"inverter.units": 2}))}


class EarthingProtectionTest(unittest.TestCase):
    def test_tt_publishes_the_resistance_limit(self):
        found = outputs(RAW)
        self.assertAlmostEqual(found["earthing.max_resistance"], 50 / 0.03)
        self.assertEqual((found["earthing.system"], found["protection.rcd_ma"]), ("TT", 30))

    def test_other_arrangements_publish_no_resistance_limit(self):
        self.assertNotIn("earthing.max_resistance", outputs(dict(RAW, earthing_system="TN-S")))

    def test_an_arrangement_without_method_is_refused(self):
        with self.assertRaises(ParameterError):
            parameters.parse(dict(RAW, earthing_system="TN-C"))

    def test_the_number_is_the_one_of_the_feeder_memo(self):
        self.assertAlmostEqual(domain.run(parameters.parse(RAW)).max_earth_resistance_ohm, 1666.666, 2)

    def test_both_languages_fill_every_marker_of_the_template(self):
        import re
        module = EarthingProtectionModule()
        directory = Registry.discover().get("earthing-protection").directory
        for code in ("es", "en"):
            text = (directory / f"template.{code}.md").read_text(encoding="utf-8")
            with language.use(code):
                p = module.parse(RAW)
                markers = module.markers(p, module.compute(p, {"inverter.units": 2}))
                installation = {"CLAUSE_STANDARDS": "", "CLAUSE_REFERENCES": ""}
            missing = set(re.findall(r"@@(\w+)@@", text)) - set(markers) - set(installation)
            self.assertEqual(missing, set(), code)

    def test_the_feeder_memo_reads_the_new_names_and_no_longer_owns_them(self):
        registry = Registry.discover()
        ac, earth = registry.get("ac-design"), registry.get("earthing-protection")
        self.assertTrue({"earthing.system", "protection.rcd_ma"} <= set(ac.requires))
        self.assertFalse([n for n in ac.publishes if "earth" in n])
        self.assertTrue({"earthing.max_resistance"} <= set(earth.publishes))
        for consumer in ("regulatory-compliance", "consolidated-report", "technical-specification"):
            manifest = registry.get(consumer)
            names = set(manifest.requires) | set(manifest.optional)
            self.assertIn("earthing.max_resistance", names, consumer)
            self.assertNotIn("ac.max_earth_resistance", names, consumer)


if __name__ == "__main__":
    unittest.main()
