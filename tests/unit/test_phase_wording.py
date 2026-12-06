import re
import unittest
from pathlib import Path

from pvharness.core import language
from pvharness.core.storage import read_json
from pvharness.core.templating import markers_in
from pvharness.shared import phrases

MODULES = Path(__file__).resolve().parents[2] / "src" / "pvharness" / "modules"
WORDED = ("ac_design", "inverter_selection")


class PhaseWordingTest(unittest.TestCase):
    def test_single_and_three_phase_give_the_same_markers(self):
        for module in WORDED:
            for code in ("es", "en"):
                with self.subTest(module=module, language=code):
                    words = read_json(MODULES / module / f"phases.{code}.json")
                    self.assertEqual(set(words["1"]), set(words["3"]))
                    name = "template.md" if code == "es" else "template.en.md"
                    used = markers_in((MODULES / module / name).read_text(encoding="utf-8"))
                    chosen = MODULES / module / f"installation.{code}.json"
                    if chosen.is_file():  # a word may also be quoted by the clauses of an installation
                        used |= set(re.findall(r"\{(\w+)\}", chosen.read_text(encoding="utf-8")))
                    self.assertTrue(set(words["3"]) <= used)

    def test_the_words_follow_the_language_of_the_run(self):
        with language.use("en"):
            words = phrases.by_phases(MODULES / "ac_design" / "module.py", 1)
        self.assertEqual(words["CORES"], "2")


if __name__ == "__main__":
    unittest.main()
