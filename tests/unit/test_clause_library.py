import itertools
import unittest

from pvharness.core import clause_library, clauses
from pvharness.core.errors import ParameterError
from pvharness.core.storage import read_json
from pvharness.modules.technical_specification import parameters
from tests.support import ROOT

DIRECTORY = ROOT / "src" / "pvharness" / "modules" / "technical_specification"
FIELDS = {name: "1" for name in ("INVERTERS", "INVERTER_KW", "AC_KW", "INVERTER", "VDC_MAX", "AC_SECTION",
                                 "BREAKER", "RCD", "MAIN_BREAKER", "CT")}


class ClauseLibraryTest(unittest.TestCase):
    def test_every_combination_of_options_fills_every_clause_in_both_languages(self):
        for language in ("es", "en"):
            library = read_json(DIRECTORY / f"clauses.{language}.json")
            groups = [g for g in library if g != "base"]
            for picked in itertools.product(*(library[g] for g in groups)):
                composed = clause_library.compose(library, dict(zip(groups, picked)), "x")
                with self.subTest(language=language, options=picked):
                    self.assertEqual(set(composed), set(parameters.CLAUSES))
                    clauses.render(composed, FIELDS)

    def test_both_languages_offer_the_same_options(self):
        shapes = [{g: sorted(v) for g, v in read_json(DIRECTORY / f"clauses.{n}.json").items()} for n in ("es", "en")]
        self.assertEqual(*shapes)

    def test_project_wording_replaces_the_library(self):
        raw = dict(clause_options=dict(grid="export", storage="none", support="roof", region="international"),
                   output_text=dict(clauses=dict(surge="own")))
        text = clause_library.apply(raw, DIRECTORY, "es", "x")["output_text"]["clauses"]
        self.assertEqual(text["surge"], "own")
        self.assertIn("cubierta", text["mounting"])

    def test_every_group_must_be_chosen(self):
        with self.assertRaisesRegex(ParameterError, "grid"):
            clause_library.apply(dict(clause_options={}), DIRECTORY, "es", "x")


if __name__ == "__main__":
    unittest.main()
