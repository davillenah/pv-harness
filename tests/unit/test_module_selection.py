import unittest

from pvharness.core.errors import ParameterError, SelectionError
from pvharness.modules.module_selection import domain
from tests.support import fits_of, parse_selection, raw_selection

TILT = 10.0


def parse(**geometry):
    raw = raw_selection()
    raw["geometry"].update(geometry)
    return parse_selection(raw)


def candidate(p, key="M-02"):
    return next(c for c in p.candidates if c.id == key)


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
    def select(self, **geometry):
        p = parse(**geometry)
        return domain.select(p, fits_of(p, TILT))

    def test_tie_is_broken_by_weight(self):
        selection = self.select()
        self.assertEqual(selection.selected, "M-02")
        self.assertEqual(selection.ranking[1], "M-01")

    def test_incomplete_candidates_are_not_eligible(self):
        evaluations = self.select().evaluations
        self.assertFalse(evaluations["M-03"].eligible)
        self.assertFalse(evaluations["M-04"].eligible)

    def test_no_eligible_candidate(self):
        with self.assertRaises(SelectionError):
            self.select(available_width_m=0.1)

    def test_the_selection_reads_the_layouts_it_is_given_and_lays_nothing_out(self):
        p = parse()
        fits = fits_of(p, TILT)
        evaluation = domain.evaluate(candidate(p), fits["M-02"], p)
        self.assertIs(evaluation.layouts, fits["M-02"])
        self.assertEqual(evaluation.kwp, max(item.kwp for item in fits["M-02"].values()))
        self.assertFalse(hasattr(domain, "layout"))

    def test_weighted_scores(self):
        scores = domain.weighted_scores({"weights": [1, 3], "scores": {"a": [4, 0]}})
        self.assertEqual(scores, {"a": 1.0})


class ModuleSelectionParametersTest(unittest.TestCase):
    def assert_rejected(self, change):
        raw = raw_selection()
        change(raw)
        with self.assertRaises(ParameterError):
            parse_selection(raw)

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
