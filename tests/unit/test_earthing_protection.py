"""The earthing and protection against indirect contact: part IV of the integrated electrical design (FV-MC-06)."""
import unittest

from pvharness.core import language
from pvharness.core.errors import ParameterError
from pvharness.core.registry import Registry
from pvharness.modules.electrical_design.earthing import domain, parameters
from pvharness.modules.electrical_design.earthing.module import EarthingProtectionModule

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

    def test_both_languages_fill_every_marker_of_the_part(self):
        import re
        module = EarthingProtectionModule()
        directory = Registry.discover().get("electrical-design").directory
        for code in ("es", "en"):
            text = (directory / f"template.{code}.md").read_text(encoding="utf-8")
            with language.use(code):
                p = module.parse(RAW)
                markers = module.markers(p, module.compute(p, {"inverter.units": 2}))
            quoted = {name[len("PE_"):] for name in re.findall(r"@@(\w+)@@", text) if name.startswith("PE_")}
            self.assertTrue(quoted)
            self.assertEqual(quoted - set(markers), set(), code)

    def test_the_feeder_part_reads_the_earthing_names_and_does_not_own_them(self):
        registry = Registry.discover()
        design = registry.get("electrical-design")
        ac = (design.directory / "ac" / "module.py").read_text(encoding="utf-8")
        self.assertIn('"earthing.system"', ac)
        self.assertIn('"protection.rcd_ma"', ac)
        self.assertNotIn("ac.max_earth_resistance", design.publishes)
        self.assertTrue({"earthing.max_resistance"} <= set(design.publishes))
        for consumer in ("regulatory-compliance", "consolidated-report", "technical-specification"):
            manifest = registry.get(consumer)
            names = set(manifest.requires) | set(manifest.optional)
            self.assertIn("earthing.max_resistance", names, consumer)
            self.assertNotIn("ac.max_earth_resistance", names, consumer)


if __name__ == "__main__":
    unittest.main()
