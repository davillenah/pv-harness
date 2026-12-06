import re
import unittest

from pvharness.core.errors import ParameterError
from pvharness.modules.technical_specification import domain, parameters
from tests.support import ROOT

TERMS = {name: 1 for name in parameters.TERMS}
CLAUSES = {name: "x" for name in parameters.CLAUSES}
TEMPLATES = ROOT / "src" / "pvharness" / "modules" / "technical_specification"
# choices of an installation; they belong to the clauses of a project, never to the template
PROJECT_CHOICES = r"existente|existing structure|inyect|zero export|bater|batter|h[ií]brid|trif|three-phase|CIRSOC|AEA"


def parse(terms=TERMS, **owner):
    return parameters.parse(dict(terms=terms, owner_requirements=owner, output_text=dict(clauses=CLAUSES)))


class TechnicalSpecificationTest(unittest.TestCase):
    def test_the_stricter_earth_limit_governs(self):
        self.assertEqual(domain.earth_limit(166.7, 10), (10, True))
        self.assertEqual(domain.earth_limit(166.7, None), (166.7, False))
        self.assertEqual(domain.earth_limit(5.0, 10), (5.0, False))

    def test_an_arrangement_without_limit_leaves_only_the_owner_requirement(self):
        self.assertEqual(domain.earth_limit(None, 10), (10, True))
        self.assertEqual(domain.earth_limit(None, None), (None, False))
        study = domain.run(parse(short_circuit_confirmed=True), domain.Design(True, None, 0, 0))
        self.assertEqual((study.earth_limit_ohm, study.open_conditions), (None, ()))

    def test_a_wind_study_that_was_not_made_is_an_open_condition_of_its_own(self):
        study = domain.run(parse(short_circuit_confirmed=True), domain.Design(None, 166.7, 0, 0))
        self.assertEqual(study.open_conditions, ("no_wind",))

    def test_unresolved_matters_stay_open(self):
        study = domain.run(parse(terms=dict(TERMS, execution_days=None), max_earth_resistance_ohm=10),
                           domain.Design(False, 166.7, 3, 2))
        self.assertEqual(study.open_conditions, ("module_wind", "short_circuit", "earth", "terms", "lists", "compliance"))
        self.assertEqual(study.issue_state, domain.DRAFT)

    def test_a_confirmed_design_has_no_open_conditions(self):
        study = domain.run(parse(max_earth_resistance_ohm=10, earth_requirement_confirmed=True,
                                 short_circuit_confirmed=True), domain.Design(True, 166.7, 0, 0))
        self.assertEqual((study.open_conditions, study.issue_state), ((), domain.ISSUABLE))

    def test_the_templates_take_no_decision_of_a_project(self):
        for name in ("template.es.md", "template.en.md"):
            text = (TEMPLATES / name).read_text(encoding="utf-8")
            self.assertEqual(re.findall(PROJECT_CHOICES, text, re.I), [], name)
            used = set(re.findall(r"@@CLAUSE_(\w+)@@", text))
            self.assertEqual(used, {clause.upper() for clause in parameters.CLAUSES}, name)

    def test_a_study_that_was_not_made_keeps_the_document_a_draft(self):
        study = domain.run(parse(short_circuit_confirmed=True), domain.Design(True, 166.7, None, None))
        self.assertEqual(study.open_conditions, ("no_lists", "no_compliance"))

    def test_every_clause_is_required(self):
        with self.assertRaisesRegex(ParameterError, "mounting"):
            parameters.parse(dict(terms=TERMS, owner_requirements={},
                                  output_text=dict(clauses=dict(CLAUSES, mounting=""))))

    def test_terms_are_positive_or_undefined(self):
        with self.assertRaisesRegex(ParameterError, "execution_days"):
            parse(terms=dict(TERMS, execution_days=0))


if __name__ == "__main__":
    unittest.main()
