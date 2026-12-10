import collections
import tempfile
import unittest
from pathlib import Path

from pvharness.core import council, installation, installation_clauses, language
from pvharness.core.registry import Registry
from tests.support import ROOT

EXCHANGE = {"modules": [{"outputs": [{"name": "production.annual", "value": 100.0},
                                     {"name": "production.exceedance", "value": {"P90": 90.0}}]}]}


class EveryAcceptedInstallationHasWordingTest(unittest.TestCase):
    def test_no_value_a_module_accepts_is_left_without_wording(self):
        registry = Registry.discover()
        for module_id in registry.ids():
            manifest = registry.get(module_id)
            for code in ("es", "en"):
                path = manifest.directory / f"installation.{code}.json"
                if not path.is_file():
                    continue
                from pvharness.core.storage import read_json
                for dimension, group in read_json(path).items():
                    accepted = manifest.installation.get("method", {}).get(dimension)
                    values = accepted or installation.DIMENSIONS.get(dimension, ())
                    if "fallback" in group or dimension == "connection":
                        continue
                    self.assertEqual(set(values) - set(group["options"]), set(), f"{module_id} {dimension}")


class DemandAssessmentTest(unittest.TestCase):
    def test_every_check_of_a_demand_counts(self):
        demand = "[check: production.annual >= 1] and [check: production.annual >= 999]"
        self.assertEqual(council.assess(demand, EXCHANGE), council.NOT_MET)

    def test_a_field_of_a_record_can_be_checked(self):
        self.assertEqual(council.assess("[check: production.exceedance.P90 >= 80]", EXCHANGE), council.MET)

    def test_a_malformed_check_is_said(self):
        self.assertEqual(council.assess("[check: production.annual => 1]", EXCHANGE), council.INVALID)


class UndeclaredHybridTest(unittest.TestCase):
    def test_a_hybrid_project_without_installation_is_not_worded_as_zero_export(self):
        manifest = Registry.discover().get("electrical-design")
        with language.use("en"):
            hybrid, _ = installation_clauses.markers(manifest, None, "en", collections.defaultdict(str), "hybrid")
        self.assertIn("battery", hybrid["CLAUSE_INV_SCOPE_STORAGE"])


class PlaceholderCountryTest(unittest.TestCase):
    def matters(self, module_id, country, code="en"):
        every = collections.defaultdict(str)
        manifest = Registry.discover().get(module_id)
        project = installation.Installation("ground", "export", 3, "low", "string", country)
        with language.use(code):
            return installation_clauses.markers(manifest, project, code, every, "on-grid")[1]

    def test_the_placeholder_country_raises_no_open_matter(self):
        for module_id in ("electrical-design",):
            for code in ("es", "en"):
                self.assertEqual(self.matters(module_id, "XX", code), [], module_id)

    def test_a_real_country_without_wording_is_still_an_open_matter(self):
        for module_id in ("electrical-design",):
            self.assertEqual(len(self.matters(module_id, "ZZ")), 1, module_id)


if __name__ == "__main__":
    unittest.main()
