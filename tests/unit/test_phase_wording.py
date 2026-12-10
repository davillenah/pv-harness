import re
import unittest
from pathlib import Path

from pvharness.core import language
from pvharness.core.storage import read_json
from pvharness.core.templating import markers_in
from pvharness.shared import phrases

MODULES = Path(__file__).resolve().parents[2] / "src" / "pvharness" / "modules"
DESIGN = MODULES / "electrical_design"
WORDED = (("ac", "AC_"), ("inverter", "INV_"))  # parts of the integrated memo and the prefix of their markers


class PhaseWordingTest(unittest.TestCase):
    def test_single_and_three_phase_give_the_same_markers(self):
        for part, prefix in WORDED:
            for code in ("es", "en"):
                with self.subTest(module=part, language=code):
                    words = read_json(DESIGN / part / f"phases.{code}.json")
                    self.assertEqual(set(words["1"]), set(words["3"]))
                    used = markers_in((DESIGN / f"template.{code}.md").read_text(encoding="utf-8"))
                    # a word may also be quoted by the clauses of an installation
                    used |= set(re.findall(r"\{(\w+)\}", (DESIGN / f"installation.{code}.json").read_text(encoding="utf-8")))
                    self.assertTrue({prefix + word for word in words["3"]} <= used, {prefix + w for w in words["3"]} - used)

    def test_the_words_follow_the_language_of_the_run(self):
        with language.use("en"):
            words = phrases.by_phases(DESIGN / "ac" / "module.py", 1)
        self.assertEqual(words["CORES"], "2")


if __name__ == "__main__":
    unittest.main()
