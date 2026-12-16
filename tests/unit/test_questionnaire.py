"""The questionnaire: questions of the council, the form, and the answers copied into the inputs."""
import json
import tempfile
import unittest
from pathlib import Path

from pvharness.core import questionnaire as q
from pvharness.core.errors import QuestionnaireError


def question(**extra):
    base = {"id": "feeder-length", "label": {"es": "Largo", "en": "Length"}, "type": "number", "expert": "ongrid",
            "path": "ac-design.feeder.length_m", "unit": "m", "min": 1, "max": 500}
    return {**base, **extra}


class QuestionnaireTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.project = Path(self.tmp.name)
        self.home = self.project / ".pvharness"
        (self.home / "inputs").mkdir(parents=True)
        data = {"feeder": {"length_m": None, "cables": [{"section_mm2": None}]}, "other": 1}
        (self.home / "inputs" / "ac-design.json").write_text(json.dumps(data), encoding="utf-8")

    def answer(self, values):
        (self.home / q.FOLDER / q.ANSWERS).write_text(json.dumps(values), encoding="utf-8")

    def inputs(self):
        return json.loads((self.home / "inputs" / "ac-design.json").read_text(encoding="utf-8"))

    def test_questions_are_recorded_and_the_folder_ignores_itself(self):
        q.add(self.project, [question()])
        self.assertEqual(q.counts(self.project), {"open": 1, "applied": 0})
        self.assertEqual((self.home / q.FOLDER / ".gitignore").read_text(), "*\n")

    def test_the_data_is_hidden_and_this_harness_draws_no_form(self):
        q.add(self.project, [question()])
        self.assertEqual(sorted(p.name for p in self.project.iterdir()), [".pvharness"])
        self.assertTrue((self.home / q.FOLDER / q.QUESTIONS).is_file())

    def test_a_path_outside_the_inputs_is_refused(self):
        with self.assertRaises(QuestionnaireError):
            q.add(self.project, [question(path="ac-design.feeder.nothing.deeper")])
        with self.assertRaises(QuestionnaireError):
            q.add(self.project, [question(path="missing-module.value")])

    def test_invalid_questions_are_refused(self):
        for bad in (question(type="date"), question(id="Bad Id"), question(path=None), question(type="choice")):
            with self.subTest(bad=bad), self.assertRaises(QuestionnaireError):
                q.add(self.project, [bad])

    def test_answers_reach_the_inputs_once_checked(self):
        q.add(self.project, [question(), question(id="section", path="ac-design.feeder.cables.0.section_mm2",
                                                    min=None, max=None)])
        self.answer({"feeder-length": 25, "section": 35})
        self.assertEqual(q.apply(self.project), ["feeder-length", "section"])
        data = self.inputs()
        self.assertEqual((data["feeder"]["length_m"], data["feeder"]["cables"][0]["section_mm2"]), (25, 35))
        self.assertEqual(q.counts(self.project), {"open": 0, "applied": 2})

    def test_one_wrong_answer_changes_nothing(self):
        q.add(self.project, [question(), question(id="other", path="ac-design.other", min=None, max=None)])
        self.answer({"feeder-length": 9000, "other": 3})
        with self.assertRaises(QuestionnaireError):
            q.apply(self.project)
        self.assertIsNone(self.inputs()["feeder"]["length_m"])

    def test_choices_lists_and_notes(self):
        q.add(self.project, [question(id="system", type="choice", options=["TN-S", "TT"], path="ac-design.other"),
                             question(id="note-one", type="note", path=None)])
        self.answer({"system": "IT"})
        with self.assertRaises(QuestionnaireError):
            q.apply(self.project)
        self.answer({"system": "TT", "note-one": " the tower is 20 m west "})
        q.apply(self.project)
        self.assertEqual(self.inputs()["other"], "TT")
        notes = json.loads((self.home / q.FOLDER / q.NOTES).read_text(encoding="utf-8"))
        self.assertEqual(notes, {"note-one": "the tower is 20 m west"})

    def test_an_answer_without_a_question_is_refused(self):
        q.add(self.project, [question()])
        self.answer({"ghost": 1})
        with self.assertRaises(QuestionnaireError):
            q.apply(self.project)

    def test_a_replaced_question_opens_again(self):
        q.add(self.project, [question()])
        self.answer({"feeder-length": 25})
        q.apply(self.project)
        q.add(self.project, [question()])
        self.assertEqual(q.counts(self.project)["open"], 1)


if __name__ == "__main__":
    unittest.main()


class InputFormTest(unittest.TestCase):
    """The complete input form: one question per data value, known values filled in, N/A recorded and never applied."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.project = Path(self.tmp.name)
        self.home = self.project / ".pvharness"
        (self.home / "inputs").mkdir(parents=True)
        data = {"feeder": {"length_m": 12.5, "insulated": True, "kind": None, "cables": [{"section_mm2": None}, {"section_mm2": 35}]},
                "monthly": [1, 2, 3], "output_text": {"title": "not a datum"}}
        (self.home / "inputs" / "ac-design.json").write_text(json.dumps(data), encoding="utf-8")
        self.schema = {"type": "object", "properties": {
            "feeder": {"type": "object", "properties": {"length_m": {"type": "number"}, "insulated": {"type": "boolean"},
                                                         "kind": {"type": "string", "enum": ["XLPE", "PVC"]},
                                                         "cables": {"type": "array", "items": {"type": "object", "properties": {
                                                             "section_mm2": {"type": "number"}}}}}},
            "monthly": {"type": "array", "items": {"type": "number"}}}}

    def form(self):
        return q.input_form(self.project, ["ac-design"], {"ac-design": self.schema}, ["tracker-geometry"])

    def saved(self):
        return json.loads((self.home / q.FOLDER / q.ANSWERS).read_text(encoding="utf-8"))

    def questions(self):
        return {x["path"]: x for x in json.loads((self.home / q.FOLDER / q.QUESTIONS).read_text(encoding="utf-8")) if x.get("path")}

    def test_every_data_value_is_asked_and_wording_is_not(self):
        total, known, blank = self.form()
        paths = set(self.questions())
        self.assertEqual(paths, {"ac-design.feeder.length_m", "ac-design.feeder.insulated", "ac-design.feeder.kind",
                                 "ac-design.feeder.cables.0.section_mm2", "ac-design.feeder.cables.1.section_mm2", "ac-design.monthly"})
        self.assertEqual((total, known, blank), (7, 4, 2))

    def test_known_values_come_filled_in_and_left_out_studies_as_not_applicable(self):
        self.form()
        saved, questions = self.saved(), self.questions()
        self.assertEqual(saved[questions["ac-design.feeder.length_m"]["id"]], 12.5)
        self.assertEqual(saved[questions["ac-design.feeder.insulated"]["id"]], "true")
        self.assertEqual(questions["ac-design.feeder.kind"]["type"], "choice")
        self.assertNotIn(questions["ac-design.feeder.kind"]["id"], saved)
        self.assertEqual(saved["module-tracker-geometry"], q.NOT_APPLICABLE)

    def test_the_round_trip_keeps_the_inputs_and_not_applicable_is_never_applied(self):
        before = json.loads((self.home / "inputs" / "ac-design.json").read_text(encoding="utf-8"))
        self.form()
        kind = self.questions()["ac-design.feeder.kind"]["id"]
        q.apply(self.project, {**self.saved(), kind: "N/A"})
        self.assertEqual(json.loads((self.home / "inputs" / "ac-design.json").read_text(encoding="utf-8")), before)
        notes = json.loads((self.home / q.FOLDER / q.NOTES).read_text(encoding="utf-8"))
        self.assertIn(kind, notes["not-applicable"])
        self.assertIn("module-tracker-geometry", notes["not-applicable"])

    def test_ids_are_stable_and_short(self):
        long_path = "electrical-design." + ".".join(["section"] * 20)
        self.assertEqual(q.form_id(long_path), q.form_id(long_path))
        self.assertLessEqual(len(q.form_id(long_path)), 64)
        self.assertRegex(q.form_id(long_path), q.SLUG)
