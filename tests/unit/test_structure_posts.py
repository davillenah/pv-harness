"""The posts under the tables are published only when the user declares them, exactly as declared."""
import copy
import unittest

from pvharness.core.errors import ParameterError
from pvharness.modules.design_basis import parameters
from pvharness.modules.design_basis.module import DesignBasisModule
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def raw_inputs(module):
    return json.loads((ROOT / "examples" / "ground-mounted" / ".pvharness" / "inputs" / f"{module}.json").read_text(encoding="utf-8"))

POSTS = {"along_offsets_m": [-0.6, 0.6], "embedment_m": 1.2, "section": "circular", "diameter_m": 0.114, "wall_m": 0.004,
         "source": "Valor ficticio del proyecto de ejemplo"}


def declared(**changes):
    raw = copy.deepcopy(raw_inputs("design-basis"))
    raw["posts"] = {**POSTS, **changes}
    return raw


def published(raw):
    module = DesignBasisModule()
    p = module.parse(raw)
    return {o.name: o.value for o in module.outputs(p, module.compute(p, {}))}


class StructurePostsTest(unittest.TestCase):
    def test_without_a_declaration_nothing_is_published(self):
        raw = copy.deepcopy(raw_inputs("design-basis"))
        raw.pop("posts", None)
        self.assertNotIn("structure.posts", published(raw))

    def test_the_declaration_is_published_as_declared_without_its_source(self):
        value = published(declared())["structure.posts"]
        self.assertEqual(value, {"along_offsets_m": [-0.6, 0.6], "embedment_m": 1.2, "section": "circular",
                                 "diameter_m": 0.114, "wall_m": 0.004})

    def test_a_rectangular_section_takes_its_two_measures(self):
        raw = declared(section="rectangular", width_m=0.1, height_m=0.05)
        raw["posts"].pop("diameter_m")
        self.assertEqual(published(raw)["structure.posts"]["height_m"], 0.05)

    def test_incomplete_or_wrong_declarations_are_refused(self):
        for changes in ({"along_offsets_m": []}, {"along_offsets_m": "x"}, {"section": "round"}, {"embedment_m": -1},
                        {"diameter_m": 0}, {"source": ""}, {"source": "@@X@@"}):
            with self.subTest(changes=changes), self.assertRaises(ParameterError):
                parameters.parse(declared(**changes))

    def test_a_declaration_without_source_or_section_measure_is_refused(self):
        for missing in ("source", "diameter_m", "embedment_m", "along_offsets_m"):
            raw = declared()
            raw["posts"].pop(missing)
            with self.subTest(missing=missing), self.assertRaises(ParameterError):
                parameters.parse(raw)

    def test_the_cad_bim_profile_sends_it_only_when_published(self):
        profile = json.loads((ROOT / "handoffs" / "cad-bim.json").read_text(encoding="utf-8"))
        self.assertIn("structure.posts", profile["optional"])
        self.assertNotIn("structure.posts", profile["outputs"])


if __name__ == "__main__":
    unittest.main()
