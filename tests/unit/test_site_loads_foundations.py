"""Site loads and foundations (FV-MC-04): checks only what the declared data allow, the rest stays open."""
import json
import re
import unittest
from pathlib import Path

from pvharness.core import language
from pvharness.core.errors import ParameterError
from pvharness.core.registry import Registry
from pvharness.modules.site_loads_foundations import domain, parameters, presenter
from pvharness.modules.site_loads_foundations.module import SiteLoadsFoundationsModule

EXAMPLE = Path(__file__).resolve().parents[2] / "examples" / "ground-mounted" / ".pvharness" / "inputs" / "site-loads-foundations.json"
REQUIREMENTS = {"pv_module.model": "Maker M1", "pv_module.mechanical": {"front_test_load_pa": 5400,
                                                                         "rear_test_load_pa": 2400},
                "design.conditions": {"load_safety_factor": 1.5}}


def example():
    return json.loads(EXAMPLE.read_text(encoding="utf-8"))


def declared():
    """The example with global design actions declared, as a mounting without its own wind study of the supports."""
    raw = example()
    raw["foundation"].update(design_uplift_kn=180, design_lateral_kn=90, design_actions_source="test value",
                             action_factor=1.5, action_factor_source="test value")
    return raw


def study(raw, **requirements):
    return domain.run(parameters.parse(raw), **{"front_test_pa": 5400, "safety_factor": 1.5, **requirements})


class SnowTest(unittest.TestCase):
    def test_a_load_within_the_reduced_test_load_passes(self):
        check = study(example()).snow
        self.assertEqual(check.status, domain.PASS)
        self.assertAlmostEqual(check.values["capacity_pa"], 3600)

    def test_a_load_above_it_fails(self):
        raw = example()
        raw["snow"]["design_load_pa"] = 3601
        self.assertEqual(study(raw).snow.status, domain.FAIL)

    def test_the_boundary_passes(self):
        raw = example()
        raw["snow"]["design_load_pa"] = 3600
        self.assertEqual(study(raw).snow.status, domain.PASS)

    def test_without_the_load_or_the_module_value_it_stays_open_and_names_it(self):
        self.assertEqual(study({}).snow.missing, ("snow.design_load",))
        self.assertEqual(study(example(), front_test_pa=None).snow.missing, ("module.front_test_load",))
        self.assertEqual(study(example(), front_test_pa="5400 / 2400").snow.status, domain.OPEN)


class FoundationTest(unittest.TestCase):
    def test_each_zone_is_compared_with_the_factored_share_of_the_action(self):
        check = study(declared()).foundation
        zone = check.values["zones"][0]
        self.assertAlmostEqual(zone["tension"]["demand_kn"], 1.5 * 180 / 40)
        self.assertEqual((zone["tension"]["status"], zone["lateral"]["status"]), (domain.PASS, domain.PASS))

    def test_a_zone_below_the_demand_fails(self):
        raw = declared()
        raw["foundation"]["zones"][1]["tension_test_kn"] = 6
        check = study(raw).foundation
        self.assertEqual(check.status, domain.FAIL)

    def test_the_required_number_of_tests_is_always_open(self):
        self.assertIn("foundation.required_test_count", study(declared()).foundation.missing)
        self.assertIn("foundation.required_test_count", study({}).foundation.missing)

    def test_without_the_factor_there_is_no_verdict(self):
        raw = declared()
        del raw["foundation"]["action_factor"], raw["foundation"]["action_factor_source"]
        zone = study(raw).foundation.values["zones"][0]
        self.assertEqual(zone["tension"]["status"], domain.OPEN)
        self.assertIn("foundation.action_factor", zone["tension"]["missing"])

    def test_the_wind_uplift_is_used_when_none_is_declared(self):
        raw = declared()
        del raw["foundation"]["design_uplift_kn"]
        self.assertEqual(study(raw).foundation.values["zones"][0]["tension"]["status"], domain.OPEN)
        found = study(raw, wind_uplift_kn=180).foundation.values["zones"][0]["tension"]
        self.assertEqual(found["status"], domain.PASS)

    def test_on_the_ground_without_declared_actions_the_tests_go_to_the_wind_study(self):
        check = study(example(), ground=True).foundation
        zone = check.values["zones"][0]
        self.assertTrue(check.values["by_wind"])
        self.assertEqual((zone["tension"]["status"], zone["lateral"]["status"]), (domain.BY_WIND, domain.BY_WIND))
        self.assertNotIn("foundation.design_uplift", check.missing)
        self.assertNotIn("foundation.action_factor", check.missing)

    def test_declared_actions_are_still_checked_on_the_ground(self):
        zone = study(declared(), ground=True).foundation.values["zones"][0]
        self.assertEqual(zone["tension"]["status"], domain.PASS)

    def test_a_zone_never_tested_is_named(self):
        raw = declared()
        raw["foundation"]["zones"][0]["tested"] = 0
        self.assertIn("foundation.tests_performed", study(raw).foundation.missing)

    def test_a_design_value_without_its_source_is_refused(self):
        raw = declared()
        del raw["foundation"]["design_actions_source"]
        with self.assertRaises(ParameterError):
            parameters.parse(raw)
        raw = example()
        del raw["snow"]["source"]
        with self.assertRaises(ParameterError):
            parameters.parse(raw)

    def test_more_tests_than_foundations_and_repeated_zones_are_refused(self):
        raw = example()
        raw["foundation"]["zones"][0]["tested"] = 99
        with self.assertRaises(ParameterError):
            parameters.parse(raw)
        raw = example()
        raw["foundation"]["zones"][1]["name"] = raw["foundation"]["zones"][0]["name"]
        with self.assertRaises(ParameterError):
            parameters.parse(raw)


class WaterAndDynamicTest(unittest.TestCase):
    def test_clearance_above_the_flood_level(self):
        self.assertEqual(study(example()).water.status, domain.PASS)
        raw = example()
        raw["water"]["live_height_m"] = 0.5
        self.assertEqual(study(raw).water.status, domain.FAIL)

    def test_without_the_clearance_required_there_is_no_verdict(self):
        raw = example()
        del raw["water"]["freeboard_m"]
        self.assertEqual(study(raw).water.missing, ("water.freeboard",))

    def test_rigid_or_flexible_by_the_declared_threshold_only(self):
        self.assertEqual(study(example()).dynamic.values["behaviour"], domain.RIGID)
        raw = example()
        raw["dynamic"]["lowest_frequency_hz"] = 0.8
        flexible = study(raw).dynamic
        self.assertEqual((flexible.status, flexible.missing), (domain.OPEN, ("dynamic.response_verification",)))

    def test_without_a_threshold_the_frequency_is_stated_and_open(self):
        raw = example()
        del raw["dynamic"]["threshold_hz"], raw["dynamic"]["threshold_source"]
        check = study(raw).dynamic
        self.assertEqual((check.status, check.missing, check.values["frequency_hz"]),
                         (domain.OPEN, ("dynamic.threshold",), 2.4))

    def test_the_corrosion_pairing_is_never_decided_without_a_stored_table(self):
        check = study(example()).corrosion
        self.assertEqual((check.status, check.missing), (domain.OPEN, ("corrosion.compatibility_table",)))
        self.assertEqual(check.values["category"], "C3")


class ModuleTest(unittest.TestCase):
    def outputs(self, raw):
        module = SiteLoadsFoundationsModule()
        p = module.parse(raw)
        results = module.compute(p, REQUIREMENTS)
        return {o.name: o.value for o in module.outputs(p, results)}, module.blockers(p, results)

    def test_an_empty_input_runs_and_states_every_open_matter(self):
        found, blockers = self.outputs({})
        self.assertEqual(set(found), {"snow.check", "corrosion.declared", "foundation.checks", "water.check",
                                      "dynamic.check"})
        self.assertEqual(len(blockers), 5)
        json.dumps(found)

    def test_a_failed_check_is_an_open_matter(self):
        raw = example()
        raw["snow"]["design_load_pa"] = 4000
        with language.use("en"):
            _, blockers = self.outputs(raw)
        self.assertTrue(any("does not comply" in b for b in blockers))

    def test_the_names_belong_to_this_module_and_it_needs_no_design_value_of_its_own(self):
        manifest = Registry.discover().get("site-loads-foundations")
        self.assertEqual(set(manifest.publishes), {"snow.check", "corrosion.declared", "foundation.checks",
                                                   "water.check", "dynamic.check"})
        self.assertIn("design.conditions", manifest.requires)
        self.assertIn("wind.global_uplift", manifest.optional)

    def test_both_languages_fill_every_marker_of_the_templates(self):
        directory = Registry.discover().get("site-loads-foundations").directory
        module = SiteLoadsFoundationsModule()
        for code in ("es", "en"):
            text = (directory / f"template.{code}.md").read_text(encoding="utf-8")
            with language.use(code):
                p = module.parse(example())
                markers = module.markers(p, module.compute(p, REQUIREMENTS))
            clauses = {"CLAUSE_PURPOSE", "CLAUSE_SUPPORT", "CLAUSE_SUPPORT_TESTS"}
            self.assertEqual(set(re.findall(r"@@(\w+)@@", text)) - set(markers) - clauses, set(), code)

    def test_the_wording_follows_the_mounting(self):
        directory = Registry.discover().get("site-loads-foundations").directory
        for code in ("es", "en"):
            options = json.loads((directory / f"installation.{code}.json").read_text(encoding="utf-8"))
            self.assertEqual(set(options["mounting"]["options"]),
                             {"ground", "existing-structure", "flat-roof", "pitched-roof"})

    def test_the_words_of_both_languages_have_the_same_keys(self):
        directory = Registry.discover().get("site-loads-foundations").directory
        es, en = (json.loads((directory / f"words.{c}.json").read_text(encoding="utf-8")) for c in ("es", "en"))
        self.assertEqual(es.keys(), en.keys())
        self.assertEqual(es["missing"].keys(), en["missing"].keys())
        self.assertEqual(es["statements"].keys(), en["statements"].keys())
        with language.use("en"):
            module = SiteLoadsFoundationsModule()
            names = {n for c in domain.run(module.parse({}), None, 1.5).__dict__.values() for n in c.missing}
        self.assertLessEqual(names, set(presenter.words()["missing"]))


if __name__ == "__main__":
    unittest.main()
