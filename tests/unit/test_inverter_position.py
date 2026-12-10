"""The layout owns where the inverters stand; the DC design reads it for the cable length."""
import unittest
from dataclasses import replace

from pvharness.core.errors import ParameterError
from pvharness.core.registry import Registry
from pvharness.modules.array_layout import parameters as layout_parameters
from pvharness.modules.electrical_design.dc import module, parameters as dc_parameters
from pvharness.shared import inverter_position

POSITION = {"ratio_of_length": 0.25, "description": "the east edge", "height_m": 2.0}
LAYOUT = {"reference_module": {"length_m": 1.7, "width_m": 1.1, "power_w": 400},
          "output_text": {"areas": {"structure": "x"}}}


class InverterPositionTest(unittest.TestCase):
    def test_the_layout_validates_and_publishes_the_position(self):
        parsed = layout_parameters.parse({**LAYOUT, "inverter_position": POSITION})
        self.assertEqual(inverter_position.publish(parsed.inverter_position)["ratio_of_length"], 0.25)

    def test_the_position_is_optional_in_the_layout(self):
        self.assertIsNone(layout_parameters.parse(LAYOUT).inverter_position)

    def test_a_position_outside_the_structure_is_refused(self):
        with self.assertRaises(ParameterError):
            layout_parameters.parse({**LAYOUT, "inverter_position": {**POSITION, "ratio_of_length": 1.5}})

    def test_the_dc_design_takes_the_position_of_the_layout(self):
        own = replace(dc_parameters.parse(self._dc()), position=inverter_position.read({**POSITION, "ratio_of_length": 0.9}))
        resolved = module.positioned(own, {"layout.inverter_position": inverter_position.publish(
            inverter_position.parse(POSITION, "x"))})
        self.assertEqual(resolved.position.ratio_of_length, 0.25)

    def test_the_dc_design_without_any_position_is_refused(self):
        with self.assertRaisesRegex(ParameterError, "inverter position"):
            module.positioned(dc_parameters.parse(self._dc()), {})

    def test_the_layout_publishes_and_the_dc_design_reads_the_name(self):
        registry = Registry.discover()
        self.assertIn("layout.inverter_position", registry.get("array-layout").publishes)
        self.assertIn("layout.inverter_position", registry.get("electrical-design").optional)

    @staticmethod
    def _dc():
        from tests.support import raw_inputs, raw_part
        data = raw_part("dc")
        data.pop("inverter_position", None)
        return data


if __name__ == "__main__":
    unittest.main()
