"""Fixes from the delivery audit of FV-MC-01 to 03 on the ground example (CHG-227)."""
import unittest

from pvharness.shared import export_limit


class ExportControllerTest(unittest.TestCase):
    def test_a_declared_controller_closes_the_open_matter(self):
        self.assertIsNotNone(export_limit.controller_open_matter("export"))
        self.assertIsNone(export_limit.controller_open_matter("export", specified=True))



class LightningStructureTest(unittest.TestCase):
    """Without a declared structure the lightning risk takes the array field from the layout."""

    def raw(self, structure=True):
        import copy, json
        from pathlib import Path
        path = Path(__file__).resolve().parents[2] / "examples" / "ground-mounted" / ".pvharness" / "inputs"
        found = copy.deepcopy(json.loads((path / "electrical-design.json").read_text(encoding="utf-8"))["earthing"])
        if structure:  # a roof: the building is declared
            found["lightning"]["structure"] = {"length_m": 40, "width_m": 20, "height_m": 6}
        return found

    def test_the_field_of_the_layout_is_the_structure(self):
        from pvharness.modules.electrical_design.earthing import module, parameters
        p = parameters.parse(self.raw(structure=False))
        self.assertIsNone(p.lightning.length_m)
        r = {"layout.occupied_length": 59.1, "layout.rows": 4, "layout.row_pitch": 3.27, "site.mount_height": 0.6,
             "layout.high_edge_rise": 0.95}
        found = module.field_structure(p.lightning, r)
        self.assertEqual((found.length_m, found.height_m), (59.1, 0.6 + 0.95))
        self.assertAlmostEqual(found.width_m, 4 * 3.27)

    def test_a_declared_structure_is_kept_and_a_missing_layout_is_named(self):
        from pvharness.core.errors import ParameterError
        from pvharness.modules.electrical_design.earthing import module, parameters
        declared = parameters.parse(self.raw()).lightning
        self.assertIs(module.field_structure(declared, {}), declared)
        with self.assertRaises(ParameterError):
            module.field_structure(parameters.parse(self.raw(structure=False)).lightning, {})



class MppVoltageCoefficientTest(unittest.TestCase):
    """The hot Vmp follows gamma_Pmax - alpha_Isc, not the open-circuit coefficient (R-093)."""

    def test_the_coefficient_of_vmp(self):
        from types import SimpleNamespace
        from pvharness.modules.module_selection.domain import mpp_voltage_coefficient
        self.assertAlmostEqual(mpp_voltage_coefficient(SimpleNamespace(g_pmax_pct=-0.35, g_isc_pct=0.05)), -0.40)
        self.assertEqual(mpp_voltage_coefficient(SimpleNamespace(g_pmax_pct=-0.35, g_isc_pct=None)), -0.35)



class CriticalDatesTest(unittest.TestCase):
    """The sun on the solstices and the equinoxes, against the reference memo of a site at 34.4 S."""

    def test_the_solstices_of_a_southern_site(self):
        from pvharness.modules.solar_resource.domain import critical_dates
        found = {d.key: d for d in critical_dates(-34.4412, -58.6970, -45.0)}
        summer, winter = found["dec_solstice"], found["jun_solstice"]
        self.assertAlmostEqual(summer.noon_altitude, 79.0, delta=0.1)
        self.assertAlmostEqual(winter.noon_altitude, 32.1, delta=0.1)
        self.assertAlmostEqual(summer.day_length_h, 14.3, delta=0.1)
        self.assertAlmostEqual(winter.day_length_h, 9.7, delta=0.1)
        self.assertAlmostEqual(summer.sunrise_h, 5 + 43 / 60, delta=0.03)
        self.assertAlmostEqual(summer.sunset_h, 20 + 2 / 60, delta=0.03)


if __name__ == "__main__":
    unittest.main()
