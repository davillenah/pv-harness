import unittest

from pvharness.core import provenance
from pvharness.core.registry import load_manifest
from tests.support import ROOT

RAW = {"candidates": [{"id": "M-01", "pmax_w": 450}, {"id": "M-02", "pmax_w": 460}], "site": {"latitude": -12.0}}
DATASHEET = {"source": "datasheet", "document": "datasheet-a.pdf", "page": 4}


class ProvenanceTest(unittest.TestCase):
    def test_a_documented_origin_has_no_problems(self):
        self.assertEqual(provenance.problems({"candidates.0.pmax_w": DATASHEET}, RAW), [])

    def test_unknown_source_missing_page_and_missing_input_are_named(self):
        found = provenance.problems({"candidates.0.pmax_w": {"source": "memory"},
                                     "candidates.1.pmax_w": {"source": "datasheet", "document": "a.pdf"},
                                     "site.longitude": {"source": "survey"}}, RAW)
        self.assertEqual(len(found), 3)
        self.assertTrue(any("site.longitude" in m and "does not exist" in m for m in found))
        self.assertTrue(any("candidates.1.pmax_w" in m and "page" in m for m in found))

    def test_a_survey_needs_no_document(self):
        self.assertEqual(provenance.problems({"site.latitude": {"source": "survey"}}, RAW), [])

    def test_the_wildcard_expands_over_list_items(self):
        self.assertEqual(provenance.expand(RAW, "candidates.*.pmax_w"), ["candidates.0.pmax_w", "candidates.1.pmax_w"])
        self.assertEqual(provenance.expand(RAW, "nothing.*.x"), [])

    def test_a_critical_input_without_origin_is_open(self):
        matters = provenance.open_matters(["candidates.*.pmax_w"], {"candidates.0.pmax_w": DATASHEET}, RAW)
        self.assertEqual(matters, ["input candidates.1.pmax_w has no documented origin (provenance)"])

    def test_an_invalid_origin_counts_as_missing(self):
        matters = provenance.open_matters(["site.latitude"], {"site.latitude": {"source": "memory"}}, RAW)
        self.assertEqual(len(matters), 1)

    def test_a_critical_input_that_holds_no_value_is_not_asked_for(self):
        self.assertEqual(provenance.open_matters(["site.longitude"], {}, RAW), [])

    def test_the_manifest_declares_critical_inputs(self):
        manifest = load_manifest(ROOT / "src" / "pvharness" / "modules" / "module_fit" / "manifest.json")
        self.assertIn("candidates.*.pmax_w", manifest.critical_inputs)


if __name__ == "__main__":
    unittest.main()
