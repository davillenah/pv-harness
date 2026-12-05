import unittest

from pvharness.core.errors import ParameterError, SelectionError
from pvharness.modules.module_selection import domain, parameters
from pvharness.shared.allowance import Allowance, longest_row, row_of
from pvharness.shared.geometry import layout
from pvharness.shared.orientation import Landscape, Portrait
from tests.support import raw_inputs

TILT = 10.0


def parse(**geometry):
    raw = raw_inputs("module-selection")
    raw["geometry"].update(geometry)
    return parameters.parse(raw)


def candidate(p, key="M-02"):
    return next(c for c in p.candidates if c.id == key)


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


class ElectricalTest(unittest.TestCase):
    def test_reference_module(self):
        p = parse()
        result = domain.electrical(candidate(p), p.conditions)
        self.assertAlmostEqual(result.tc_max, 68.75)
        self.assertAlmostEqual(result.voc_cold, 55.04)
        self.assertEqual((result.n1500, result.n1000), (27, 18))

    def test_incomplete_data_gives_none(self):
        p = parse()
        self.assertIsNone(domain.electrical(candidate(p, "M-03"), p.conditions))


class SelectionTest(unittest.TestCase):
    def test_tie_is_broken_by_weight(self):
        selection = domain.select(parse(), TILT)
        self.assertEqual(selection.selected, "M-02")
        self.assertEqual(selection.ranking[1], "M-01")

    def test_incomplete_candidates_are_not_eligible(self):
        evaluations = domain.select(parse(), TILT).evaluations
        self.assertFalse(evaluations["M-03"].eligible)
        self.assertFalse(evaluations["M-04"].eligible)

    def test_no_eligible_candidate(self):
        with self.assertRaises(SelectionError):
            domain.select(parse(available_width_m=0.1), TILT)

    def test_weighted_scores(self):
        scores = domain.weighted_scores({"weights": [1, 3], "scores": {"a": [4, 0]}})
        self.assertEqual(scores, {"a": 1.0})


class ModuleSelectionParametersTest(unittest.TestCase):
    def assert_rejected(self, change):
        raw = raw_inputs("module-selection")
        change(raw)
        with self.assertRaises(ParameterError):
            parameters.parse(raw)

    def test_negative_length(self):
        self.assert_rejected(lambda r: r["geometry"].update(available_length_m=-1))

    def test_unknown_check_state(self):
        self.assert_rejected(lambda r: r["candidates"][0]["checks"].update(iec61215="maybe"))

    def test_duplicated_candidate(self):
        self.assert_rejected(lambda r: r["candidates"].append(r["candidates"][0]))

    def test_inverted_temperatures(self):
        self.assert_rejected(lambda r: r["conditions"].update(ambient_min_c=30, ambient_max_c=20))


if __name__ == "__main__":
    unittest.main()
