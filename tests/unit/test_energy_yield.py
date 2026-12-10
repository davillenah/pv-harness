"""The energy production and yield assessment (FV-MC-03) replaces the production, plane losses and row shading memos."""
import re
import tempfile
import unittest
from pathlib import Path

from pvharness.core.errors import DependencyError, ParameterError
from pvharness.core.pipeline import execution_order
from pvharness.core.registry import Registry
from pvharness.core.storage import read_json
from pvharness.modules.energy_yield import indicators, presenter
from pvharness.modules.energy_yield.module import PARTS, EnergyYieldModule
from tests.integration.test_examples import EXAMPLES, run

OLD_MEMOS = ("sizing-production", "site-losses", "row-shading")
MONTH = {"H": 4.0, "Hd": 1.5, "HT": 5.0, "days": 30, "ta": 18.0}


def built(temp, example):
    found = [p for p in (Path(temp) / example).rglob("report.md") if p.parent.name == "energy-yield"]
    return found[0].read_text(encoding="utf-8")


class ManifestTest(unittest.TestCase):
    def test_one_module_replaces_the_three_memos_and_the_solar_resource_stays(self):
        ids = Registry.discover().ids()
        self.assertIn("energy-yield", ids)
        self.assertIn("solar-resource", ids)
        for old in OLD_MEMOS:
            self.assertNotIn(old, ids)

    def test_the_plane_losses_give_way_to_a_shading_study(self):
        registry = Registry.discover()
        shading, memo = registry.get("shading"), registry.get("energy-yield")
        for listed in ([shading, memo], [memo, shading]):
            names = [m.id for m in listed]
            self.assertTrue(execution_order(listed, set(memo.requires) | {"system_type"} | set(shading.requires)), names)

    def test_a_deferred_output_must_be_one_the_module_may_omit(self):
        manifest = Registry.discover().get("energy-yield")
        self.assertTrue(set(manifest.deferred) <= set(manifest.may_omit) & set(manifest.publishes))

    def test_two_modules_that_both_insist_on_an_output_still_conflict(self):
        registry = Registry.discover()
        shading = registry.get("shading")
        with self.assertRaises(DependencyError):
            execution_order([shading, shading.__class__(**{**shading.__dict__, "id": "other"})], {"system_type"})


class InputsTest(unittest.TestCase):
    def raw(self, example="ground-mounted"):
        return read_json(EXAMPLES / example / ".pvharness" / "inputs" / "energy-yield.json")

    def test_each_part_reads_its_own_section_and_the_optional_ones_may_be_absent(self):
        self.assertEqual(set(EnergyYieldModule().parse(self.raw()).parts), {part.name for part in PARTS})
        self.assertEqual(set(EnergyYieldModule().parse(self.raw("residential-pitched-roof")).parts),
                         {"site", "production"})

    def test_production_is_required_and_unknown_sections_are_named(self):
        raw = self.raw()
        del raw["production"]
        with self.assertRaisesRegex(ParameterError, "production"):
            EnergyYieldModule().parse(raw)
        with self.assertRaisesRegex(ParameterError, "unknown sections extra"):
            EnergyYieldModule().parse(dict(self.raw(), extra={}))

    def test_the_site_part_is_refused_when_a_shading_study_gives_the_same_losses(self):
        module = EnergyYieldModule()
        with self.assertRaisesRegex(ParameterError, "remove the section 'site'"):
            module.before(PARTS[0], None, {"shading.incidence_loss": 1.0})

    def test_rows_need_a_layout(self):
        with self.assertRaisesRegex(ParameterError, "energy-yield"):
            EnergyYieldModule().before(PARTS[1], None, {})


class IndicatorsTest(unittest.TestCase):
    def test_the_reference_yield_equals_the_plane_irradiation_and_pr_is_their_ratio(self):
        found = indicators.monthly([MONTH, MONTH], [1200.0, 1350.0], 10.0)
        self.assertAlmostEqual(found[0].reference_yield, 150.0)
        self.assertAlmostEqual(found[0].final_yield, 120.0)
        self.assertAlmostEqual(found[0].performance_ratio, 0.8)
        self.assertAlmostEqual(found[-1].reference_yield, 300.0)
        self.assertAlmostEqual(found[-1].performance_ratio, 255.0 / 300.0)

    def test_resource_and_transposition_gain(self):
        months = [MONTH, dict(MONTH, HT=3.0)]
        self.assertAlmostEqual(indicators.transposition_gain_pct(months), 0.0)
        self.assertEqual(indicators.resource([MONTH])[0], indicators.Resource(120.0, 45.0, 150.0, 18.0))


class OpenItemsTest(unittest.TestCase):
    def test_every_aspect_without_a_method_is_an_open_matter_in_both_languages(self):
        for code in ("es", "en"):
            said = read_json(Path(presenter.__file__).parent / f"words.{code}.json")
            self.assertEqual(set(said["open"]), set(presenter.OPEN), code)
            self.assertEqual(set(said["open_names"]), set(presenter.OPEN), code)


class ExampleTest(unittest.TestCase):
    def test_both_languages_render_every_part_with_the_new_figures(self):
        for code, parts in (("es", ("Parte I.", "Parte II.", "Parte III.")), ("en", ("Part I.", "Part II.", "Part III."))):
            with tempfile.TemporaryDirectory() as temp:
                _, reports = run("ground-mounted", code, temp)
                report = next(r for r in reports if r.module_id == "energy-yield")
                text = built(temp, "ground-mounted")
                self.assertNotIn("@@", text)
                for part in parts:
                    self.assertIn(part, text)
                # the example declares the grid emission factor and the module and operation losses: those are not open
                self.assertEqual(len([b for b in report.blockers if "harness" in b]), len(presenter.OPEN) - 3)
                self.assertEqual(len([b for b in report.blockers if re.search("obstac|obstác", b)]), 1)

    def test_a_pitched_roof_has_no_rows_and_says_so(self):
        with tempfile.TemporaryDirectory() as temp:
            run("residential-pitched-roof", "en", temp)
            text = built(temp, "residential-pitched-roof")
        self.assertNotIn("@@", text)
        self.assertIn("There is no shade between rows", text)


if __name__ == "__main__":
    unittest.main()
