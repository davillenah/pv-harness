"""Second round of the delivery audit: open demands, export limit, memos that may be absent, ground wording."""
import shutil
from collections import defaultdict
import tempfile
import unittest
from pathlib import Path

from pvharness.core.project import home
from pvharness.core import installation, installation_clauses
from pvharness.core.council import ACCEPTED, Council
from pvharness.core.errors import ParameterError
from pvharness.core.pipeline import Pipeline
from pvharness.core.project import Project
from pvharness.core.registry import Registry
from pvharness.core.simulation import _open_demands, simulate
from pvharness.core.storage import read_json
from pvharness.modules.design_basis import parameters as basis_parameters
from tests.integration.test_examples import EXAMPLES, SyntheticTransport
from tests.support import edit_json

EXCHANGE = {"modules": [{"outputs": [{"name": "inverter.dc_ac_ratio", "value": 1.2},
                                     {"name": "dc.string_plan", "value": {"count": 4}}]}]}


def run_edited(example, code, temp, edit=None, modules=()):
    """The example with some inputs changed: ``edit`` maps an input file name to a function that changes it."""
    target = Path(temp) / example
    shutil.copytree(EXAMPLES / example, target, ignore=shutil.ignore_patterns("build", "cache", "simulations"))
    for name, change in (edit or {}).items():
        edit_json(home(target) / name, change)
    if modules:
        edit_json(home(target) / "project.json", lambda d: d["modules"].extend(modules))
    pipeline = Pipeline(Project.load(target), Registry.discover(), draw_figures=False,
                        transport=SyntheticTransport(), report_language=code)
    return pipeline, pipeline.run()


def reports(example, code, edit=None, modules=()):
    with tempfile.TemporaryDirectory() as temp:
        pipeline, done = run_edited(example, code, temp, edit, modules)
        texts = {}
        for path in Path(temp).rglob("report.md"):
            texts[path.parent.name] = path.read_text(encoding="utf-8")
        return pipeline, {r.module_id: r.blockers for r in done}, texts


def undeclared(data):
    """The ground example declares a fictitious export limit; this removes it to test the open matter."""
    data["grid"].pop("export_limit_kw", None)
    data["grid"].pop("export_response_s", None)


def grid(**values):
    def change(data):
        data["grid"].update(values)
    return {"inputs/design-basis.json": change}


class OpenDemandsTest(unittest.TestCase):
    def test_a_demand_in_force_with_a_met_check_is_not_an_open_matter(self):
        self.assertEqual(_open_demands(["raise the ratio [check: inverter.dc_ac_ratio >= 1]"], EXCHANGE, "en"), [])

    def test_a_check_that_fails_is_listed_as_not_met(self):
        found = _open_demands(["keep the ratio low [check: inverter.dc_ac_ratio <= 1]"], EXCHANGE, "en")
        self.assertEqual(len(found), 1)
        self.assertIn("not met", found[0])
        self.assertIn("keep the ratio low", found[0])

    def test_a_demand_without_check_or_with_one_the_engine_cannot_read_is_not_verified(self):
        for demand in ("verify the anchorage (CHG-085) and CHG-090", "bad [check: inverter.dc_ac_ratio >> 1]"):
            for code, words in (("en", "not verified by the engine"), ("es", "no verificada por el motor")):
                found = _open_demands([demand], EXCHANGE, code)
                self.assertEqual(len(found), 1, demand)
                self.assertIn(words, found[0])
                self.assertIn(demand, found[0])
        self.assertIn("[CHG-085, CHG-090]", _open_demands(["verify (CHG-085) and CHG-090"], EXCHANGE, "en")[0])
        self.assertNotIn("[CHG", _open_demands(["verify the anchorage"], EXCHANGE, "en")[0])

    def test_only_accepted_proposals_are_in_force(self):
        with tempfile.TemporaryDirectory() as temp:
            council = Council(temp)
            council.propose("on-grid", 1, "x\n\n## Problem\np\n\n## New demands\n- first demand", "2026-01-01")
            self.assertEqual(council.demands_in_force("on-grid"), [])
            council.decide("on-grid", 1, ACCEPTED)
            self.assertEqual(council.demands_in_force("on-grid"), ["first demand"])
            self.assertEqual(council.demands_in_force("off-grid"), [])

    def test_the_summary_lists_the_open_demands_and_counts_them(self):
        with tempfile.TemporaryDirectory() as temp:
            target = Path(temp) / "project"
            shutil.copytree(EXAMPLES / "ground-mounted", target)
            kwargs = dict(draw_figures=False, transport=SyntheticTransport(), root=Path(temp) / "simulations")
            first = simulate(Project.load(target), Registry.discover(), **kwargs)
            self.assertNotIn("demands", first.status["blockers"])
            council = Council(target)
            system = Project.load(target).system_type
            council.propose(system, 1, "x\n\n## Problem\np\n\n## New demands\n"
                            "- raise the ratio [check: inverter.dc_ac_ratio >= 0.1]\n"
                            "- keep it low [check: inverter.dc_ac_ratio <= 0.1]\n"
                            "- study the cabling (CHG-085)", "2026-01-01")
            council.decide(system, 1, ACCEPTED)
            second = simulate(Project.load(target), Registry.discover(), **kwargs)
            matters = second.status["blockers"]["demands"]
            self.assertEqual(len(matters), 2)
            self.assertTrue(any("CHG-085" in m and "no verificada" in m for m in matters))
            self.assertTrue(any("keep it low" in m and "no cumplida" in m for m in matters))
            self.assertEqual(second.status["state"], "draft")
            summary = (second.directory / "es" / "LEEME.md").read_text(encoding="utf-8")
            self.assertIn("study the cabling (CHG-085)", summary)


class ExportLimitTest(unittest.TestCase):
    def test_an_exporting_project_without_a_limit_makes_no_compliance_statement(self):
        for code, matter, claim in (("en", "export limit and the response time are not declared", "Not applicable"),
                                    ("es", "No se declaran el límite de inyección ni el tiempo de respuesta", "No aplica")):
            _, blockers, texts = reports("ground-mounted", code, {"inputs/design-basis.json": undeclared})
            for module in ("electrical-design",):
                self.assertTrue([b for b in blockers[module] if matter in b], f"{code} {module}")
            self.assertNotIn(claim, texts["electrical-design"])
            self.assertIn(matter.lower(), texts["electrical-design"].lower())

    def test_a_declared_limit_is_stated_and_closes_the_matter(self):
        _, blockers, texts = reports("ground-mounted", "en", grid(export_limit_kw=40, export_response_s=2))
        for module in ("electrical-design",):
            self.assertFalse([b for b in blockers[module] if "export limit" in b.lower()], module)
            self.assertIn("40 kW", texts[module])
            self.assertIn("2 s", texts[module])

    def test_a_limit_without_its_response_time_stays_open_and_names_it(self):
        def limit_only(data):
            undeclared(data)
            data["grid"]["export_limit_kw"] = 40

        _, blockers, _ = reports("ground-mounted", "en", {"inputs/design-basis.json": limit_only})
        self.assertTrue([b for b in blockers["electrical-design"] if "response time" in b and "not declared" in b])

    def test_a_zero_export_project_is_unaffected(self):
        def zero(data):
            data["installation"]["connection"] = "zero-export"
        with tempfile.TemporaryDirectory() as temp:
            target = Path(temp) / "p"
            shutil.copytree(EXAMPLES / "ground-mounted", target)
            edit_json(home(target) / "project.json", zero)
            pipeline = Pipeline(Project.load(target), Registry.discover(), draw_figures=False,
                                transport=SyntheticTransport(), report_language="en")
            done = pipeline.run()
        for report in done:
            self.assertFalse([b for b in report.blockers if "export limit" in b.lower()], report.module_id)

    def test_the_limit_is_validated_and_published_only_when_declared(self):
        base = read_json(home(EXAMPLES / "ground-mounted") / "inputs" / "design-basis.json")
        undeclared(base)
        self.assertNotIn("export_limit_kw", basis_parameters.parse(base).grid)
        declared = dict(base, grid=dict(base["grid"], export_limit_kw=25.5, export_response_s=2))
        self.assertEqual(basis_parameters.parse(declared).grid["export_limit_kw"], 25.5)
        nulled = dict(base, grid=dict(base["grid"], export_limit_kw=None))
        self.assertNotIn("export_limit_kw", basis_parameters.parse(nulled).grid)
        for wrong in (-1, "40", True):
            with self.assertRaises(ParameterError):
                basis_parameters.parse(dict(base, grid=dict(base["grid"], export_limit_kw=wrong)))


class ModulesPresentTest(unittest.TestCase):
    def manifest(self, module):
        return Registry.discover().get(module)

    def test_a_sentence_names_a_memo_only_when_its_module_is_in_the_project(self):
        manifest = self.manifest("array-layout")
        for code, memo in (("en", "PV-CR-04"), ("es", "FV-MC-04")):
            with_wind, _ = installation_clauses.markers(manifest, None, code, defaultdict(str, ADOPTED_OVERHANG="0.2"), "on-grid",
                                                        ("array-layout", "wind-action"))
            without, _ = installation_clauses.markers(manifest, None, code, defaultdict(str, ADOPTED_OVERHANG="0.2"), "on-grid",
                                                      ("array-layout",))
            for name in ("CLAUSE_WIND_TILT_INPUT", "CLAUSE_WIND_EDGES", "CLAUSE_WIND_PENDING"):
                self.assertIn(memo, with_wind[name])
                self.assertIn(memo, without[name])  # the structural memo is issued and holds the open matter
                self.assertNotEqual(with_wind[name], without[name])
        self.assertIn("not calculated", installation_clauses.markers(manifest, None, "en", defaultdict(str, ADOPTED_OVERHANG="0"),
                                                                      "on-grid", ())[0]["CLAUSE_WIND_EDGES"])

    def test_existing_modules_need_no_change_and_the_default_is_no_module(self):
        manifest = self.manifest("module-fit")
        marked, _ = installation_clauses.markers(manifest, None, "en", defaultdict(str))
        self.assertIn("CLAUSE_AVAILABLE_PLACE", marked)

    def test_the_pipeline_lists_the_modules_that_will_run_not_those_without_a_method(self):
        pipeline, _, _ = reports("ground-mounted", "en", modules=("wind-action",))
        self.assertIn("energy-yield", pipeline.present)
        self.assertNotIn("wind-action", pipeline.present)

    def test_array_layout_does_not_send_the_reader_to_a_wind_study_that_is_not_issued(self):
        manifest = self.manifest("array-layout")
        for code, memo, said in (("en", "PV-CR-04", "not calculated"), ("es", "FV-MC-04", "no se calcula")):
            without, _ = installation_clauses.markers(manifest, None, code, defaultdict(str, ADOPTED_OVERHANG="0"),
                                                      "on-grid", ("array-layout",))
            self.assertIn(memo, without["CLAUSE_WIND_EDGES"])
            self.assertIn(said, without["CLAUSE_WIND_EDGES"])

    def test_the_wind_of_a_ground_array_counts_as_the_wind_study_of_the_memos(self):
        for code, memo in (("en", "PV-CR-04"), ("es", "FV-MC-04")):
            _, _, texts = reports("ground-mounted", code)
            self.assertIn(memo, texts["array-layout"])

    def test_the_production_memo_names_the_loss_parts_that_ran(self):
        _, _, ground = reports("ground-mounted", "en")
        self.assertIn("come from the solar resource and geometry report PV-CR-01 (incidence angle)", ground["energy-yield"])
        self.assertIn("and shade between rows", ground["energy-yield"])
        _, _, roof = reports("residential-pitched-roof", "en")
        self.assertNotIn("and shade between rows", roof["energy-yield"])
        self.assertIn("There is no shade between rows", roof["energy-yield"])
        _, _, spanish = reports("ground-mounted", "es")
        self.assertIn("(ángulo de incidencia) y sombras entre filas", spanish["energy-yield"])


class GroundDesignBasisTest(unittest.TestCase):
    def test_a_ground_project_speaks_of_ground_and_keeps_no_rail_segment(self):
        for code, words in (("en", ("Available ground", "the available ground", "Rail")),
                            ("es", ("Terreno disponible", "el terreno disponible", "riel"))):
            _, blockers, texts = reports("ground-mounted", code)
            text = texts["design-basis"]
            self.assertIn(words[0], text)
            self.assertIn(words[1], text)
            self.assertNotIn(words[2].lower(), text.lower())
            self.assertFalse([b for b in blockers["design-basis"] if "wording" in b or "redacción" in b])

    def test_the_existing_structure_keeps_its_wording(self):
        manifest = Registry.discover().get("design-basis")
        existing = installation.Installation("existing-structure", "zero-export", 3, "low", "string", "XX")
        marked, matters = installation_clauses.markers(manifest, existing, "en", defaultdict(str, RAIL_SEGMENT_MAX="6"))
        self.assertEqual(matters, [])
        self.assertEqual(marked["CLAUSE_AVAILABLE_HEADING"], "## Available structure")
        self.assertIn("rail segment", marked["CLAUSE_EXTENT_ROWS"])

    def test_the_wind_line_is_the_wind_of_the_thermal_model(self):
        for code, label, old in (("en", "Wind speed of the thermal model", "Design wind speed over the modules"),
                                 ("es", "Velocidad de viento del modelo térmico", "Velocidad de viento de diseño sobre los módulos")):
            _, _, texts = reports("ground-mounted", code)
            self.assertIn(label, texts["design-basis"])
            self.assertNotIn(old, texts["design-basis"])


def unknown(data):
    """The money of the example made unknown, as in a project that has not loaded it yet."""
    data["money"].update(capex=None, opex_annual=None, tariff=None, discount_rate=None)


class EconomicMattersTest(unittest.TestCase):
    def test_undefined_indicators_raise_an_open_matter_naming_what_is_missing(self):
        for code, words in (("en", ("investment cost", "tariff", "discount rate", "left undefined")),
                            ("es", ("costo de inversión", "tarifa", "tasa de descuento", "A definir"))):
            _, blockers, _ = reports("ground-mounted", code, {"inputs/economic-evaluation.json": unknown})
            text = " ".join(blockers["economic-evaluation"])
            for word in words:
                self.assertIn(word, text)

    def test_loaded_economic_data_leave_no_open_matter(self):
        def loaded(data):
            data["money"].update(capex=100000, opex_annual=1000, tariff=0.1, discount_rate=0.08)
        _, blockers, _ = reports("ground-mounted", "en", {"inputs/economic-evaluation.json": loaded})
        self.assertFalse([b for b in blockers["economic-evaluation"] if "undefined" in b])

    def test_a_single_missing_item_is_the_only_one_named(self):
        def partial(data):
            data["money"].update(capex=100000, opex_annual=1000, tariff=0.1, discount_rate=None)
        _, blockers, _ = reports("ground-mounted", "en", {"inputs/economic-evaluation.json": partial})
        text = " ".join(blockers["economic-evaluation"])
        self.assertIn("discount rate", text)
        self.assertNotIn("tariff", text)


if __name__ == "__main__":
    unittest.main()
