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



class LeapfrogParametersTest(unittest.TestCase):
    def raw(self, **cable):
        import copy, json
        from pathlib import Path
        path = Path(__file__).resolve().parents[2] / "examples" / "ground-mounted" / ".pvharness" / "inputs"
        found = copy.deepcopy(json.loads((path / "electrical-design.json").read_text(encoding="utf-8"))["dc"])
        found["cable"].update(cable)
        return found

    def test_the_length_adds_the_cable_of_every_jump(self):
        from pvharness.modules.electrical_design.dc import domain, parameters
        from tests.unit.test_dc_design import INVERTER, MODULE, PLAN
        site = domain.Site(MODULE, INVERTER, PLAN, 1.0, 100.0, 1.25)
        series = domain.build_strings(site, parameters.parse(self.raw()).cable, 50.0)
        jumped = domain.build_strings(site, parameters.parse(self.raw(wiring="leapfrog",
                                                                       leapfrog_extra_m_per_module=0.8)).cable, 50.0)
        for plain, leap in zip(series, jumped):
            near = min(domain.string_ends(site, 50.0, leap.first, leap.last))
            self.assertAlmostEqual(leap.length_m, 2 * near + 0.8 * (leap.last - leap.first + 1))
            self.assertGreaterEqual(plain.length_m, 0)

    def test_the_wiring_must_be_known_and_needs_its_jump_cable(self):
        from pvharness.core.errors import ParameterError
        from pvharness.modules.electrical_design.dc import parameters
        with self.assertRaises(ParameterError):
            parameters.parse(self.raw(wiring="star"))
        with self.assertRaises(ParameterError):
            parameters.parse(self.raw(wiring="leapfrog"))


    def test_the_wiring_paragraph_is_written_only_for_leapfrog(self):
        from types import SimpleNamespace
        from pvharness.core import language
        from pvharness.modules.electrical_design.dc import presenter
        for code, word in (("es", "salto de rana"), ("en", "leapfrog")):
            with language.use(code):
                for extra, expected in ((None, False), (0.8, True)):
                    shown = presenter.Presenter.__new__(presenter.Presenter)
                    shown.p = SimpleNamespace(cable=SimpleNamespace(leapfrog_extra_m=extra),
                                              position=SimpleNamespace(height_m=1.5))
                    shown.context = SimpleNamespace(site=SimpleNamespace(mount_height_m=3.5))
                    shown.p.cable.extra_length_m = None
                    text = shown._wiring()
                    self.assertEqual(word in text, expected)
                    if expected:
                        self.assertIn("0,8" if code == "es" else "0.8", text)
                        self.assertNotIn("@@", text)



class ReferenceChaptersTest(unittest.TestCase):
    """The three memos follow the chapters of the reference memos (FV-MC-01 to 03), in both languages."""

    CHAPTERS = {
        "memo_01_solar": {"es": ("Objeto y alcance", "Normativa, fuentes y documentación gráfica asociada",
                                  "Caracterización geográfica y climática del emplazamiento",
                                  "Caracterización mensual del recurso solar",
                                  "Geometría solar, brújula de acimut y disco de irradiación",
                                  "Implantación del generador y separación entre filas",
                                  "Análisis de horizonte y sombras cercanas",
                                  "Incertidumbre solarimétrica y rendimiento base")},
        "memo_02_electrical": {"es": ("Objeto y alcance", "Normativa y planos eléctricos asociados", "Datos de entrada",
                                       "Selección de equipamiento", "Ingeniería de corriente continua",
                                       "Ingeniería de corriente alterna y acoplamiento",
                                       "Cortocircuito, canalizaciones, puesta a tierra y comunicaciones")},
        "memo_03_yield": {"es": ("Objeto y alcance", "Normativa y documentación asociada", "Datos de entrada",
                                  "Producción energética del primer año",
                                  "Indicadores de rendimiento y balance mensual")},
    }

    def test_the_chapters_come_in_the_order_of_the_reference(self):
        import re
        from pathlib import Path
        base = Path(__file__).resolve().parents[2] / "src" / "pvharness" / "documents"
        for memo, languages in self.CHAPTERS.items():
            for code, expected in languages.items():
                text = (base / memo / f"template.{code}.md").read_text(encoding="utf-8")
                found = tuple(t for t in re.findall(r"^# (.+?)\s*$", text, re.M) if t in expected)
                with self.subTest(memo=memo, language=code):
                    self.assertEqual(found, expected)

    def test_the_methodology_is_an_annex(self):
        from pathlib import Path
        base = Path(__file__).resolve().parents[2] / "src" / "pvharness" / "documents"
        for memo in ("memo_02_electrical", "memo_03_yield"):
            text = (base / memo / "template.es.md").read_text(encoding="utf-8")
            self.assertIn("## Anexo D - ", text)
            self.assertNotIn("# Metodología", text.replace("## Anexo D", ""))


if __name__ == "__main__":
    unittest.main()
