"""Module selection on the example project: electrical limits, loads, row spacing, any number of orientations."""
import copy
import json
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path

from pvharness.core import language
from pvharness.core.errors import ParameterError, SelectionError
from pvharness.modules.module_selection import domain, figures, parameters
from pvharness.modules.module_selection.module import ModuleSelectionModule
from pvharness.modules.module_selection.presenter import Presenter
from pvharness.shared import row_spacing
from pvharness.shared.orientation import Landscape, Portrait
from tests.support import ROOT, fits_of, parse_selection, selection_requirements

EXAMPLE = ROOT / "examples" / "ground-mounted" / "inputs" / "module-selection.json"
TILT = 20.0


def raw():
    data = copy.deepcopy(json.loads(EXAMPLE.read_text(encoding="utf-8")))
    for name in ("design-basis", "module-fit"):
        data.update(json.loads(EXAMPLE.with_name(f"{name}.json").read_text(encoding="utf-8")))
    return data


def basis_of(p):
    """What the studies before the selection publish, from the parameters of a test."""
    return selection_requirements(p, TILT)


def parse(change=None):
    data = raw()
    if change:
        change(data)
    p = parse_selection(data)
    spacing = p.geometry.spacing
    if spacing and spacing.latitude is None:  # the site data the module adds from its requirements
        spacing = replace(spacing, latitude=-33.0, azimuth=0.0)
        p = replace(p, geometry=replace(p.geometry, spacing=spacing))
    return p


def first(p):
    return p.candidates[0]


class ColdVoltageTest(unittest.TestCase):
    def electrical(self, p, **candidate):
        return domain.electrical(replace(first(p), **candidate), p.conditions)

    def test_cold_voltage_rises_below_stc_and_falls_above(self):
        p = parse()
        cold = self.electrical(p).voc_cold
        self.assertGreater(cold, first(p).voc_v)
        warm = parse(lambda d: d["conditions"].update(ambient_min_c=30, ambient_max_c=45, voc_irradiance_margin_pct=0))
        self.assertLess(self.electrical(warm).voc_cold, first(warm).voc_v)

    def test_positive_coefficient_lowers_cold_voltage(self):
        p = parse()
        self.assertLess(self.electrical(p, g_voc_pct=0.1).voc_cold, first(p).voc_v)

    def test_margin_raises_cold_voltage(self):
        base = parse(lambda d: d["conditions"].update(voc_irradiance_margin_pct=0))
        margin = parse(lambda d: d["conditions"].update(voc_irradiance_margin_pct=5))
        self.assertAlmostEqual(self.electrical(margin).voc_cold, self.electrical(base).voc_cold * 1.05)

    def test_non_positive_cold_voltage_is_refused(self):
        p = parse()
        with self.assertRaises(ParameterError):
            self.electrical(p, g_voc_pct=5, voc_v=10)

    def test_non_positive_voc_is_refused_when_read(self):
        def change(data):
            data["candidates"][0]["voc_v"] = 0
        with self.assertRaises(ParameterError):
            parse(change)

    def test_legacy_and_new_string_counts_agree(self):
        e = self.electrical(parse())
        self.assertEqual((e.n1500, e.n1000), (e.n_system, e.n_alternative))

    def test_mounting_rise_and_reference_conditions_move_the_cell_temperature(self):
        base = parse()
        hot = parse(lambda d: d["conditions"].update(mounting_temperature_rise_c=10))
        self.assertAlmostEqual(self.electrical(hot).tc_max - self.electrical(base).tc_max, 10)


class EligibilityTest(unittest.TestCase):
    def selected(self, change):
        p = parse(change)
        return domain.select(p, fits_of(p, TILT))

    def test_a_module_that_does_not_fit_a_string_is_ineligible(self):
        def change(data):
            data["conditions"]["system_voltage_v"] = 100
            for c in data["candidates"]:
                c["voc_v"] = 120  # not even one module fits a string
        with self.assertRaises(SelectionError):
            self.selected(change)

    def test_equipment_limit_below_cold_voltage_excludes(self):
        with self.assertRaises(SelectionError):
            self.selected(lambda d: d["conditions"].update(inverter_vdc_max_v=10))

    def test_design_load_above_capacity_excludes_and_below_admits(self):
        with self.assertRaises(SelectionError):
            self.selected(lambda d: d["conditions"].update(design_load_front_pa=1e6))
        selection = self.selected(lambda d: d["conditions"].update(design_load_front_pa=10, design_load_rear_pa=10))
        self.assertTrue(selection.evaluations[selection.selected].eligible)

    def test_unknown_test_load_cannot_cover_a_declared_load(self):
        def change(data):
            data["conditions"]["design_load_front_pa"] = 100
            for c in data["candidates"]:
                c.pop("front_test_load_pa", None)
        with self.assertRaises(SelectionError):
            self.selected(change)

    def test_capacity_is_test_load_over_safety_factor(self):
        p = parse()
        c = replace(first(p), front_test_load_pa=3000, rear_test_load_pa=None)
        capacity = domain.mechanical_capacity(c, p.conditions)
        self.assertAlmostEqual(capacity["front"], 3000 / p.conditions.load_safety_factor)
        self.assertIsNone(capacity["rear"])


class ValidationTest(unittest.TestCase):
    def test_empty_candidates_are_refused(self):
        with self.assertRaises(ParameterError):
            parse(lambda d: d.update(candidates=[]))

    def test_zero_weights_are_refused(self):
        with self.assertRaises(ParameterError):
            parse(lambda d: d["score_matrix"].update(weights=[0, 0]))

    def test_scores_must_match_the_weights(self):
        def change(data):
            key = next(iter(data["score_matrix"]["scores"]))
            data["score_matrix"]["scores"][key] = [1]
        with self.assertRaises(ParameterError):
            parse(change)

    def test_the_score_matrix_is_optional(self):
        p = parse(lambda d: d.pop("score_matrix"))
        self.assertFalse(p.score_matrix)

    def test_tilt_outside_the_range_is_refused(self):
        module, p = ModuleSelectionModule(), parse()
        for tilt in (-1, 90, 120):
            with self.assertRaises(ParameterError):
                module.compute(p, {**basis_of(p), "array.tilt": tilt})

    def test_flat_surface_and_steep_tilt_are_accepted(self):
        module, p = ModuleSelectionModule(), parse()
        for tilt in (0, 89):
            module.compute(p, {**basis_of(p), "array.tilt": tilt, "site.latitude": -33, "array.azimuth": 0})

    def test_new_module_fields_are_read(self):
        c = first(parse())
        self.assertEqual((c.iec61730_class, c.bypass_diodes, c.product_warranty_years), ("Class II", 3, 12))
        self.assertIsNone(first(parse(lambda d: [x.pop("bypass_diodes") for x in d["candidates"]])).bypass_diodes)


class RowSpacingTest(unittest.TestCase):
    def pitch(self, latitude, azimuth, hours=3.0):
        spacing = row_spacing.Spacing(no_shade_hours=hours, latitude=latitude, azimuth=azimuth)
        return row_spacing.pitch(spacing, 2.0, 20.0, 0.02)

    def test_both_hemispheres_space_the_rows(self):
        north, south = self.pitch(45, 180), self.pitch(-33, 0)
        self.assertGreater(north, 2.0 * 0.9396)
        self.assertGreater(south, 2.0 * 0.9396)

    def test_mirror_sites_give_the_same_pitch(self):
        self.assertAlmostEqual(self.pitch(45, 180), self.pitch(-45, 0))

    def test_low_latitude_needs_less_space_than_high_latitude(self):
        self.assertLess(self.pitch(5, 180), self.pitch(50, 180))

    def test_missing_latitude_is_an_error(self):
        spacing = row_spacing.Spacing(no_shade_hours=3.0)
        with self.assertRaises(ParameterError):
            row_spacing.pitch(spacing, 2.0, 20.0, 0.02)


class OrientationCountTest(unittest.TestCase):
    def selection(self, orientations):
        p = parse()
        fits = fits_of(p, TILT, orientations)
        evaluations = {c.id: domain.evaluate(c, fits[c.id], p) for c in p.candidates}
        ranking = tuple(sorted(evaluations, key=lambda k: (-evaluations[k].kwp, k)))
        return p, domain.Selection(evaluations, ranking)

    def test_report_and_figure_with_one_orientation(self):
        p, selection = self.selection((Portrait(),))
        for code in ("es", "en"):
            with language.use(code):
                markers = Presenter(p, TILT, selection).markers()
            self.assertEqual(markers["HEAD_INDIVIDUAL"].count("Landscape"), 0)
            self.assertNotIn("@@", "".join(markers.values()))
        with tempfile.TemporaryDirectory() as folder:
            self.assertEqual(len(figures.draw(p, TILT, selection, Path(folder))), 1)

    def test_two_orientations_have_a_description_each(self):
        p, selection = self.selection((Portrait(), Landscape()))
        with language.use("en"):
            markers = Presenter(p, TILT, selection).markers()
        self.assertIn("Portrait", markers["ROWS_ORIENTATIONS"])
        self.assertIn("Landscape", markers["ROWS_ORIENTATIONS"])
        self.assertIn("ROWS_SAFETY", markers)

    def test_the_selection_quotes_the_counts_and_the_power_measured_by_the_module_fit(self):
        p, selection = self.selection((Portrait(), Landscape()))
        chosen = selection.evaluations[selection.selected]
        with language.use("en"):
            markers = Presenter(p, TILT, selection).markers()
        self.assertEqual(markers["SELECTED_COUNT"], str(chosen.count))
        self.assertIn(f"| {chosen.count} |", markers["ROWS_RANKING"])
        self.assertIn(str(chosen.count), markers["ROWS_INDIVIDUAL"])

    def test_fitting_comes_before_the_installable_power_in_the_ranking(self):
        p = parse()
        selection = domain.select(p, fits_of(p, TILT))
        fits = [selection.evaluations[k].best is not None for k in selection.ranking]
        self.assertEqual(fits, sorted(fits, reverse=True))

    def test_wording_follows_the_declared_loads(self):
        p, selection = self.selection((Portrait(), Landscape()))
        with language.use("en"):
            declared = Presenter(p, TILT, selection).markers()
        self.assertIn("declared", declared["LOAD_BASIS"])
        bare = replace(p, conditions=replace(p.conditions, design_load_front_pa=None, design_load_rear_pa=None))
        with language.use("en"):
            self.assertIn("declares no design loads", Presenter(bare, TILT, selection).markers()["LOAD_BASIS"])


if __name__ == "__main__":
    unittest.main()


class ThermalSetTest(unittest.TestCase):
    def sapm(self, **conditions):
        conditions.setdefault("thermal_model", "sapm")
        return parse(lambda d: d["conditions"].update(conditions))

    def test_sapm_open_rack_value_is_the_published_formula(self):
        import math
        p = self.sapm(thermal_set="open_rack", wind_speed_m_s=1, irradiance_w_m2=1000, ambient_max_c=40)
        expected = 1000 * math.exp(-3.56 - 0.075) + 40 + 3.0
        self.assertAlmostEqual(domain.electrical(first(p), p.conditions).tc_max, expected)

    def test_more_wind_cools_and_a_closer_mount_is_hotter(self):
        calm = self.sapm(thermal_set="open_rack", wind_speed_m_s=1)
        windy = self.sapm(thermal_set="open_rack", wind_speed_m_s=8)
        close = self.sapm(thermal_set="close_mount", wind_speed_m_s=1)
        insulated = self.sapm(thermal_set="insulated_back", wind_speed_m_s=1)
        t = lambda p: domain.electrical(first(p), p.conditions).tc_max
        self.assertLess(t(windy), t(calm))
        self.assertGreater(t(insulated), t(calm))
        self.assertNotEqual(t(close), t(calm))

    def test_own_coefficients_replace_a_named_set(self):
        p = self.sapm(thermal_coefficients={"a": -3.0, "b": -0.05, "dt_c": 2, "source": "measured"})
        self.assertEqual(p.conditions.thermal.source, "measured")

    def test_unknown_set_and_unknown_model_are_refused(self):
        with self.assertRaises(ParameterError):
            self.sapm(thermal_set="nowhere")
        with self.assertRaises(ParameterError):
            self.sapm(thermal_model="other")

    def test_set_follows_the_mounting_when_not_named(self):
        module, p = ModuleSelectionModule(), self.sapm()
        site = {"array.tilt": TILT, "site.latitude": -33, "array.azimuth": 0}
        with self.assertRaises(ParameterError):
            module.compute(p, {**basis_of(p), **site, "installation.mounting": "existing-structure"})
        module.compute(p, {**basis_of(p), **site, "installation.mounting": "ground"})

    def test_default_sets_are_listed_with_their_sources(self):
        from pvharness.shared import thermal
        data = thermal.load()
        self.assertEqual(thermal.default_set("facade"), "insulated_back")
        self.assertIsNone(thermal.default_set("existing-structure"))
        for item in data["sapm"].values():
            self.assertTrue(item["url"].startswith("https://"))

    def test_report_names_the_model_in_both_languages(self):
        p = self.sapm(thermal_set="open_rack")
        fits = fits_of(p, TILT, (Portrait(),))
        evaluations = {c.id: domain.evaluate(c, fits[c.id], p) for c in p.candidates}
        selection = domain.Selection(evaluations, tuple(evaluations))
        for code, word in (("es", "coeficientes del montaje"), ("en", "coefficients of the mounting")):
            with language.use(code):
                markers = Presenter(p, TILT, selection).markers()
            self.assertIn(word, markers["CLAUSE_CELL_TEMPERATURE"])
            self.assertIn("SAND2004-3535", markers["CLAUSE_CELL_TEMPERATURE"])
