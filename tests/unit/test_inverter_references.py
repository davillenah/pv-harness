"""The anti-islanding test reference and the DC residual current device type come from the inverter data sheet."""
import json
import unittest
from pathlib import Path

from pvharness.core.errors import ParameterError
from pvharness.modules.electrical_design.inverter import parameters

EXAMPLE = Path(__file__).resolve().parents[2] / "examples" / "ground-mounted" / ".pvharness" / "inputs" / "electrical-design.json"


def raw():
    return json.loads(EXAMPLE.read_text(encoding="utf-8"))["inverter"]


class InverterReferencesTest(unittest.TestCase):
    def test_the_references_are_read_from_each_inverter(self):
        inverter = parameters.parse(raw()).inverters[0]
        self.assertEqual((inverter.anti_islanding, inverter.dc_rcd_type), ("IEC 62116", "Tipo B (RCMU)"))

    def test_they_are_optional(self):
        data = raw()
        for item in data["inverters"]:
            del item["anti_islanding_reference"], item["dc_rcd_type"]
        inverter = parameters.parse(data).inverters[0]
        self.assertEqual((inverter.anti_islanding, inverter.dc_rcd_type), (None, None))

    def test_a_reference_must_be_a_short_plain_text(self):
        for bad in ("", "x" * 121, "@@MARKER@@", 5):
            data = raw()
            data["inverters"][0]["dc_rcd_type"] = bad
            with self.subTest(bad=bad), self.assertRaises(ParameterError):
                parameters.parse(data)


if __name__ == "__main__":
    unittest.main()
