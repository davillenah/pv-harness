"""Module fit: every candidate laid out in every orientation, nothing selected, the measures published as values."""
import copy
import json
import tempfile
import unittest
from dataclasses import asdict, replace
from pathlib import Path

from pvharness.core import language
from pvharness.core.errors import ParameterError
from pvharness.core.registry import Registry
from pvharness.modules.design_basis.module import geometry_data
from pvharness.modules.module_fit import domain, figures, parameters
from pvharness.modules.module_fit.module import ModuleFitModule
from pvharness.modules.module_fit.presenter import Presenter
from pvharness.shared import catalogue
from pvharness.shared.allowance import Allowance, longest_row, row_of
from pvharness.shared.geometry import Layout, SpacedLayout, layout, layout_from
from pvharness.shared.orientation import Landscape, Portrait
from tests.support import ROOT, fits_of, parse_selection, raw_selection

TILT = 10.0
EXAMPLE = ROOT / "examples" / "ground-mounted" / ".pvharness" / "inputs"


def parse(**geometry):
    raw = raw_selection()
    raw["geometry"].update(geometry)
    return parse_selection(raw)


def candidate(p, key="M-02"):
    return next(c for c in p.candidates if c.id == key)


def example(change=None):
    """The fictitious ground-mounted example: its candidates, its structure and the parameters of the fit."""
    data = {name: json.loads((EXAMPLE / f"{name}.json").read_text(encoding="utf-8"))
            for name in ("module-fit", "design-basis", "module-selection")}
    if change:
        change(data)
    p = parse_selection({**data["module-selection"], **data["design-basis"], **data["module-fit"]})
    spacing = p.geometry.spacing
    if spacing and spacing.latitude is None:
        p = replace(p, geometry=replace(p.geometry, spacing=replace(spacing, latitude=-33.0, azimuth=0.0)))
    return p


def requirements(p, **extra):
    return {"structure.geometry": geometry_data(p.geometry), "array.tilt": TILT, **extra}


def study(p):
    """What the module fit computes for the candidates and the structure of the parameters."""
    return ModuleFitModule().compute(parameters.Parameters(p.candidates), requirements(p))


class OrientationTest(unittest.TestCase):
    def test_portrait_puts_long_side_across(self):
        module = candidate(parse())
        along, across = Portrait().sides(module)
        self.assertLess(along, across)
        self.assertEqual(Landscape().sides(module), (across, along))


class LayoutTest(unittest.TestCase):
    def place(self, orientation, **geometry):
        p = parse(**geometry)
        return layout(candidate(p), orientation, p.geometry, TILT)

    def test_reference_counts(self):
        self.assertEqual(self.place(Portrait()).count, 114)
        self.assertEqual(self.place(Landscape()).count, 57)

    def test_without_overhang_portrait_does_not_fit(self):
        result = self.place(Portrait(), max_overhang_per_side_m=0.0)
        self.assertFalse(result.admissible)
        self.assertEqual(result.count, 0)

    def test_modules_removed_for_structure(self):
        base, reduced = self.place(Portrait()), self.place(Portrait(), modules_removed_for_structure=2)
        self.assertEqual(reduced.count, base.count - 2)
        self.assertLess(reduced.occupied_length_m, base.occupied_length_m)

    def test_removal_never_goes_negative(self):
        self.assertEqual(self.place(Portrait(), modules_removed_for_structure=999).count, 0)

    def test_length_is_an_input(self):
        self.assertLess(self.place(Portrait(), available_length_m=67).count, 58)

    def test_exact_fit_counts_the_last_module(self):
        module = candidate(parse())
        length = 3 * module.width_m + 2 * 0.02 + 2 * 0.5
        self.assertEqual(self.place(Portrait(), available_length_m=length).count, 3)

    def test_occupied_length_never_exceeds_available(self):
        for orientation in (Portrait(), Landscape()):
            self.assertLessEqual(self.place(orientation).occupied_length_m, 134)


class AllowanceTest(unittest.TestCase):
    ALLOWANCE = Allowance(0.5, 15.0, 0.10, 1, 0.70)

    def test_segments_breaks_and_walkway(self):
        row = longest_row(134, 1.134, 0.02, self.ALLOWANCE)
        self.assertEqual((row.modules, row.segments, row.expansion_breaks, row.walkways), (114, 9, 7, 1))
        self.assertAlmostEqual(row.occupied_m, 132.776)

    def test_end_clearance_is_respected(self):
        for length in (20, 67, 134, 250):
            row = longest_row(length, 1.134, 0.02, self.ALLOWANCE)
            self.assertGreaterEqual((length - row.occupied_m) / 2, 0.5 - 1e-9)

    def test_single_segment_has_no_walkway(self):
        self.assertEqual(row_of(5, 1.134, 0.02, self.ALLOWANCE).walkways, 0)

    def test_nothing_fits(self):
        self.assertEqual(longest_row(1.0, 1.134, 0.02, self.ALLOWANCE).modules, 0)


class FitTest(unittest.TestCase):
    def test_every_candidate_is_laid_out_in_every_orientation_and_none_is_selected(self):
        p = example()
        fits = domain.fit_all(p.candidates, p.geometry, 20.0)
        self.assertEqual(list(fits), [c.id for c in p.candidates])
        for layouts in fits.values():
            self.assertEqual(list(layouts), [o for o in ("Portrait", "Landscape")])
        self.assertFalse(hasattr(domain, "select"))

    def test_the_layout_is_the_shared_one(self):
        p = example()
        first = p.candidates[0]
        expected = layout(first, Landscape(), p.geometry, 20.0)
        self.assertEqual(domain.fit_candidate(first, p.geometry, 20.0)["Landscape"], expected)

    def test_a_single_orientation_can_be_asked_for(self):
        p = example()
        self.assertEqual(list(domain.fit_candidate(p.candidates[0], p.geometry, 20.0, (Portrait(),))), ["Portrait"])

    def test_totals_count_candidates_combinations_and_admissible_ones(self):
        p = example()
        fits = domain.fit_all(p.candidates, p.geometry, 20.0)
        candidates, combinations, admissible = domain.totals(fits)
        self.assertEqual((candidates, combinations), (len(p.candidates), 2 * len(p.candidates)))
        self.assertEqual(admissible, sum(item.admissible for layouts in fits.values() for item in layouts.values()))

    def test_ground_and_flat_roof_need_a_spacing_rule(self):
        p = example()
        bare = replace(p, geometry=replace(p.geometry, spacing=None))
        module = ModuleFitModule()
        for mounting in ("ground", "flat-roof"):
            with self.assertRaises(ParameterError):
                module.compute(parameters.Parameters(p.candidates), requirements(bare, **{"installation.mounting": mounting}))
        module.compute(parameters.Parameters(p.candidates), requirements(bare, **{"installation.mounting": "pitched-roof"}))

    def test_tilt_outside_the_range_is_refused(self):
        p = example()
        for tilt in (-1, 90, 120):
            with self.assertRaises(ParameterError):
                ModuleFitModule().compute(parameters.Parameters(p.candidates), {**requirements(p), "array.tilt": tilt})


class PublishedValuesTest(unittest.TestCase):
    def outputs(self, p):
        module = ModuleFitModule()
        found = {o.name: o for o in module.outputs(parameters.Parameters(p.candidates), study(p))}
        return found

    def test_the_catalogue_and_the_fit_are_the_only_names_published(self):
        found = self.outputs(example())
        self.assertEqual(sorted(found), ["catalogue.modules", "fit.modules"])

    def test_the_catalogue_rebuilds_the_candidates_through_json(self):
        p = example()
        data = json.loads(json.dumps(self.outputs(p)["catalogue.modules"].value))
        self.assertEqual(catalogue.candidates_from(data), p.candidates)

    def test_the_fit_rebuilds_every_layout_through_json(self):
        p = example()
        data = json.loads(json.dumps(self.outputs(p)["fit.modules"].value))
        expected = fits_of(p, TILT)
        for key, layouts in data.items():
            for name, item in layouts.items():
                self.assertEqual(layout_from(item), expected[key][name])

    def test_spaced_and_coplanar_layouts_keep_their_own_kind(self):
        spaced = example()
        coplanar = replace(spaced, geometry=replace(spaced.geometry, spacing=None))
        self.assertIsInstance(layout_from(asdict(fits_of(spaced, TILT)["M-01"]["Portrait"])), SpacedLayout)
        self.assertIsInstance(layout_from(asdict(fits_of(coplanar, TILT)["M-01"]["Portrait"])), Layout)
        self.assertNotIsInstance(layout_from(asdict(fits_of(coplanar, TILT)["M-01"]["Portrait"])), SpacedLayout)

    def test_the_catalogue_is_declared_not_calculated(self):
        self.assertEqual(self.outputs(example())["catalogue.modules"].origin, "declared")


class CatalogueInputsTest(unittest.TestCase):
    def raw(self):
        return copy.deepcopy(json.loads((EXAMPLE / "module-fit.json").read_text(encoding="utf-8")))

    def test_the_candidates_are_the_only_input(self):
        self.assertEqual(list(self.raw()), ["candidates"])

    def test_unknown_check_state_is_refused(self):
        data = self.raw()
        data["candidates"][0]["checks"]["iec61215"] = "maybe"
        with self.assertRaises(ParameterError):
            parameters.parse(data)

    def test_duplicated_and_missing_candidates_are_refused(self):
        data = self.raw()
        data["candidates"].append(data["candidates"][0])
        with self.assertRaises(ParameterError):
            parameters.parse(data)
        with self.assertRaises(ParameterError):
            parameters.parse({"candidates": []})

    def test_the_errors_name_the_module_that_owns_the_catalogue(self):
        with self.assertRaisesRegex(ParameterError, "module-fit.candidates"):
            parameters.parse({"candidates": []})

    def test_the_selection_no_longer_reads_candidates(self):
        from pvharness.modules.module_selection import parameters as selection
        raw = json.loads((EXAMPLE / "module-selection.json").read_text(encoding="utf-8"))
        self.assertNotIn("candidates", raw)
        self.assertEqual(selection.parse(raw).candidates, ())


class ReportTest(unittest.TestCase):
    def markers(self, code, p=None):
        p = p or example()
        with language.use(code):
            return Presenter(parameters.Parameters(p.candidates), study(p)).markers()

    def test_every_marker_has_a_value_in_both_languages(self):
        for code in ("es", "en"):
            self.assertNotIn("@@", "".join(self.markers(code).values()))

    def test_the_report_states_the_modules_and_the_dimensions_that_fit(self):
        p = example()
        first = p.candidates[0]
        text = self.markers("en")["LIST_FIT"]
        self.assertIn(f"{first.id}, Portrait", text)
        self.assertIn(f"{first.length_m * 1000:.0f} × {first.width_m * 1000:.0f} mm".replace(".", ","), text.replace(".", ","))
        self.assertIn("fit in", text)
        self.assertEqual(self.markers("en")["CANDIDATE_COUNT"], str(len(p.candidates)))

    def test_a_combination_that_does_not_fit_says_so(self):
        p = example(lambda d: d["design-basis"]["geometry"].update(available_width_m=0.3, max_overhang_per_side_m=0.0))
        self.assertIn("no module", self.markers("en", p)["LIST_FIT"])
        self.assertIn("ningún módulo", self.markers("es", p)["LIST_FIT"])

    def test_one_row_per_candidate_and_orientation(self):
        p = example()
        for marker in ("ROWS_FIT", "ROWS_MEASURES"):
            self.assertEqual(len(self.markers("es")[marker].splitlines()), 2 * len(p.candidates))

    def test_wording_follows_the_spacing(self):
        p = example()
        spaced = self.markers("en", p)["CLAUSE_ROW_METHOD"]
        self.assertIn("tilted rows", spaced)
        bare = replace(p, geometry=replace(p.geometry, spacing=None))
        self.assertIn("coplanar", self.markers("en", bare)["CLAUSE_ROW_METHOD"])

    def test_one_chart_of_the_modules_that_fit(self):
        p = example()
        for code in ("es", "en"):
            with tempfile.TemporaryDirectory() as folder, language.use(code):
                paths = figures.draw(parameters.Parameters(p.candidates), study(p), Path(folder))
                self.assertEqual([path.name for path in paths], ["modules_fitted.png"])
                self.assertGreater(paths[0].stat().st_size, 0)


class ManifestsTest(unittest.TestCase):
    """The three module memos: what each asks, what each publishes and where it is delivered."""

    @classmethod
    def setUpClass(cls):
        registry = Registry.discover()
        cls.fit, cls.selection, cls.layout = (registry.get(i) for i in ("module-fit", "module-selection", "array-layout"))

    def test_the_fit_asks_how_the_candidates_fit_and_publishes_two_families_nobody_else_does(self):
        self.assertEqual(self.fit.question, "How does each candidate module physically fit the structure?")
        self.assertEqual(sorted(self.fit.publishes), ["catalogue.modules", "fit.modules"])
        self.assertEqual(self.fit.installation["method"], self.selection.installation["method"])

    def test_the_fit_is_delivered_as_fv_mc_02_in_both_languages(self):
        self.assertEqual(list(self.fit.delivery["es"]), ["02_Ajuste_Fisico_de_Modulos", "FV-MC-02-A_Ajuste_Fisico_de_Modulos"])
        self.assertEqual(list(self.fit.delivery["en"]), ["02_Module_Fit", "PV-CR-02-A_Module_Fit"])

    def test_the_selection_is_fv_mc_03_and_reads_what_the_fit_publishes(self):
        self.assertEqual(self.selection.question, "Which photovoltaic module is the best one to use?")
        self.assertEqual(self.selection.delivery["es"][0], "02_Seleccion_de_Modulos")
        self.assertEqual(self.selection.delivery["en"][0], "02_Module_Selection")
        self.assertTrue({"catalogue.modules", "fit.modules"} <= set(self.selection.requires))
        self.assertTrue(set(self.fit.publishes) <= set(self.selection.requires))
        self.assertTrue(all(name.startswith("pv_module.") for name in self.selection.publishes))

    def test_the_layout_is_fv_mc_03_l_and_still_finds_the_module_it_places(self):
        self.assertIn("part of FV-MC-01", self.layout.title)
        self.assertEqual(list(self.layout.delivery["es"]), ["01_Implantacion_y_Layout", "FV-MC-01-L_Implantacion_y_Layout"])
        self.assertEqual(list(self.layout.delivery["en"]), ["01_Layout", "PV-CR-01-L_Array_Layout"])
        wanted = {name for name in self.layout.requires if name.startswith("pv_module.")}
        self.assertTrue(wanted and wanted <= set(self.selection.publishes))


if __name__ == "__main__":
    unittest.main()
