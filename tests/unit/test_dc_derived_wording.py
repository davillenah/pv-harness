"""A project made before the derived-ampacity wording existed still gets the sentence: the module carries it."""
import json
import unittest
from pathlib import Path

from pvharness.shared.cable_ampacity import INSTALLATIONS

WORDS = Path(__file__).resolve().parents[2] / "src" / "pvharness" / "modules" / "electrical_design" / "dc"


class DerivedWordingTest(unittest.TestCase):
    def test_every_installation_and_the_sentence_have_wording_in_both_languages(self):
        values = dict(section=6, base=70, method="x", temp=120, under=60, factor=0.9, iz=63, relation="r", isc=20, which="w")
        for language in ("es", "en"):
            with self.subTest(language=language):
                words = json.loads((WORDS / f"words.{language}.json").read_text(encoding="utf-8"))
                for name in INSTALLATIONS:
                    self.assertTrue(words[f"installation_{name}"])
                self.assertIn("63", words["ampacity_derived"].format(**values))


if __name__ == "__main__":
    unittest.main()
