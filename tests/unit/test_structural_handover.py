"""FV-HD-01: closed data of the generator for the structural engineer."""
import unittest

from pvharness.core.errors import ParameterError
from pvharness.modules.structural_handover import domain, parameters


def generator(**changes):
    data = dict(modules=100, brand="B", model="M", power_w=725, technology="TOPCon", length_m=2.384, width_m=1.303,
                thickness_m=0.033, weight_kg=37.5, tilt_deg=45, azimuth_deg=28, portrait=True, rows=1,
                pitch_m=1.318, occupied_length_m=131.8, inverters=2, inverter_model="I", inverter_weight_kg=105)
    data.update(changes)
    return domain.Generator(**data)


class StructuralHandoverTest(unittest.TestCase):
    def test_weights_and_plane_of_an_upright_module(self):
        sheet = domain.run(generator())
        self.assertAlmostEqual(sheet.total_weight_kg, 3750)
        self.assertAlmostEqual(sheet.inverter_total_kg, 210)
        self.assertAlmostEqual(sheet.rise_m, 1.686, places=3)  # 2.384 x sin 45
        self.assertAlmostEqual(sheet.projection_m, 1.686, places=3)

    def test_a_lying_module_takes_its_width_along_the_slope(self):
        sheet = domain.run(generator(portrait=False, tilt_deg=30))
        self.assertAlmostEqual(sheet.rise_m, 1.303 / 2, places=4)

    def test_without_inverters_there_is_no_inverter_weight(self):
        self.assertIsNone(domain.run(generator(inverters=None, inverter_weight_kg=None)).inverter_total_kg)

    def test_a_declared_row_needs_every_field(self):
        raw = dict(test_load_front_pa=5400, test_load_rear_pa=2400, test_load_source="manual",
                   assumptions=[dict(item="Bases", value="")])
        with self.assertRaises(ParameterError):
            parameters.parse(raw)

    def test_questions_may_not_be_blank(self):
        raw = dict(test_load_front_pa=5400, test_load_rear_pa=2400, test_load_source="manual", questions=[" "])
        with self.assertRaises(ParameterError):
            parameters.parse(raw)


if __name__ == "__main__":
    unittest.main()


class WindOfTheSpecificationTest(unittest.TestCase):
    """CHG-241: the specification says where the wind loads come from."""

    def test_the_basis_follows_what_the_project_studied(self):
        from pvharness.modules.technical_specification.context import wind_basis
        self.assertEqual(wind_basis({"wind.design_basis": {}}), "wind_action")
        self.assertEqual(wind_basis({"ground_wind.module_check": {}}), "ground_wind")
        self.assertEqual(wind_basis({"handover.structural": {}}), "handover")
        self.assertEqual(wind_basis({}), "none")

    def test_a_ground_array_checks_its_module_on_both_faces(self):
        from pvharness.modules.technical_specification.context import module_capacity
        self.assertTrue(module_capacity({"ground_wind.module_check": dict(down_ok=True, up_ok=True)}))
        self.assertFalse(module_capacity({"ground_wind.module_check": dict(down_ok=True, up_ok=False)}))
        self.assertIsNone(module_capacity({"ground_wind.module_check": dict(down_ok=None, up_ok=True)}))

    def test_wind_handed_to_the_structural_engineer_is_not_an_open_condition(self):
        from pvharness.modules.technical_specification import domain as spec
        self.assertNotIn(spec.NO_WIND, self._open(spec, True))
        self.assertIn(spec.NO_WIND, self._open(spec, False))

    @staticmethod
    def _open(spec, handed_over):
        from types import SimpleNamespace
        p = SimpleNamespace(owner_earth_ohm=None, terms={}, short_circuit_confirmed=True, owner_earth_confirmed=True)
        return spec.run(p, spec.Design(None, None, 0, 0, handed_over)).open_conditions


class ReplacedDocumentTest(unittest.TestCase):
    def test_the_data_sheet_replaces_the_structural_memo(self):
        from pvharness.core import documents
        memo = next(d for d in documents.discover() if d.id == "memo-04-structural")
        self.assertEqual(documents.issued([memo], ["design-basis"]), [memo])
        self.assertEqual(documents.issued([memo], ["design-basis", "structural-handover"]), [])
