import unittest

from pvharness.core.errors import ParameterError
from pvharness.modules.equipment_lists import context, domain, parameters

STRINGS = [dict(string="S1", inverter=1, mppt=1, modules=["M001", "M002"], circuit_length_m=20.0),
           dict(string="S2", inverter=1, mppt=2, modules=["M003", "M004"], circuit_length_m=30.0)]
REQUIREMENTS = {
    "layout.module_count": 4, "layout.dc_power": 2.0, "inverter.units": 1, "dc.strings": STRINGS, "dc.section": 6,
    "pv_module.datasheet": dict(brand="B", model="M", pmax_w=500), "ac.ct_ratio": "100/5",
    "inverter.unit": dict(brand="I", model="X", pac_nom_kw=2),
    "ac.feeder": dict(section_mm2=4, breaker_a=16, main_breaker_a=20, rcd_ma=30, length_m=10),
    "structure.geometry": dict(length_m=5)}
WORDING = dict(service="{string}", origin="{first}-{last}", destination="{inverter}/{mppt}", cable="c",
               section="{dc_section}")
RAW = dict(
    materials=[dict(category="c", description="module", specification="{module_model}", quantity="modules", unit="u"),
               dict(category="c", description="clamp", specification="s", quantity={"of": "modules", "times": 4},
                    unit="u"),
               dict(category="c", description="tray", specification="s", quantity=None, unit="m")],
    extra_cables=[dict(code="X", service="s", origin="o", destination="d", cable="c", section="s", length_m=None)],
    output_text=dict(cables=dict(dc=WORDING, ac=dict(WORDING, service="ac {inverter}", origin="o", destination="d",
                                                     section="{ac_section}"))))


class EquipmentListsTest(unittest.TestCase):
    def study(self, raw=RAW):
        return domain.run(parameters.parse(raw), context.build(REQUIREMENTS))

    def test_quantities_follow_the_design_and_say_their_origin(self):
        rows = [(m.quantity, m.state) for m in self.study().materials]
        self.assertEqual(rows, [(4, domain.CALCULATED), (16, domain.ESTIMATED), (None, domain.PENDING)])

    def test_cables_per_string_and_inverter(self):
        study = self.study()
        self.assertEqual([c.code for c in study.cables], ["DC-S1", "DC-S2", "AC-01", "X"])
        self.assertEqual(study.cables[0].length_m, 10.0)
        self.assertEqual((study.cables[0].origin, study.dc_total_m, study.ac_total_m), ("M001-M002", 50.0, 10))
        self.assertEqual(study.pending, 2)

    def test_unknown_quantity_is_rejected(self):
        raw = dict(RAW, materials=[dict(RAW["materials"][0], quantity="nothing")])
        with self.assertRaisesRegex(ParameterError, "nothing"):
            self.study(raw)

    def test_incomplete_item_is_rejected(self):
        with self.assertRaisesRegex(ParameterError, "missing"):
            parameters.parse(dict(RAW, materials=[{"category": "c"}]))


if __name__ == "__main__":
    unittest.main()
