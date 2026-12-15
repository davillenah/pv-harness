"""Counts in words with the figure in the running text of a delivery (CHG-244)."""
import unittest

from pvharness.core import spelled

NOUNS = {"módulos": "m", "strings": "m", "string": "m", "caja": "f", "cajas": "f", "inversores": "m", "grupo": "m",
         "fila": "f", "filas": "f"}


class NumberWordsTest(unittest.TestCase):
    def test_spanish(self):
        cases = {1: "un", 2: "dos", 13: "trece", 21: "veintiún", 48: "cuarenta y ocho", 100: "cien", 101: "ciento un",
                 200: "doscientos", 1000: "mil", 2973: "dos mil novecientos setenta y tres"}
        for n, said in cases.items():
            self.assertEqual(spelled.spanish(n), said)

    def test_spanish_feminine(self):
        self.assertEqual(spelled.spanish(1, True), "una")
        self.assertEqual(spelled.spanish(21, True), "veintiuna")
        self.assertEqual(spelled.spanish(200, True), "doscientas")

    def test_english(self):
        self.assertEqual(spelled.english(48), "forty-eight")
        self.assertEqual(spelled.english(121), "one hundred and twenty-one")
        self.assertEqual(spelled.english(2000), "two thousand")


class CountsInWordsTest(unittest.TestCase):
    def say(self, text):
        return spelled.counts_in_words(text, "es", NOUNS)

    def test_a_count_before_a_listed_noun_is_spelled(self):
        self.assertEqual(self.say("Los 100 módulos forman 8 strings y 1 caja."),
                         "Los cien (100) módulos forman ocho (8) strings y una (1) caja.")

    def test_tables_headings_and_formulas_stay(self):
        for text in ("| 8 strings | 2 inversores |", "## 8 strings", "$n = 12 módulos$", "$$", "![8 strings](x.png)"):
            self.assertEqual(self.say(text), text)

    def test_measures_decimals_and_spelled_counts_stay(self):
        for text in ("cable de 4 mm²", "2,5 módulos", "1.000 módulos", "dos (2) inversores", "13-13-12-12 módulos"):
            self.assertEqual(self.say(text), text)

    def test_a_count_in_a_list_stays(self):
        self.assertEqual(self.say("strings de 13 y 12 módulos"), "strings de 13 y 12 módulos")

    def test_a_count_of_one_takes_the_singular(self):
        self.assertEqual(self.say("recibe 1 strings en 1 filas"), "recibe un (1) string en una (1) fila")

    def test_a_display_formula_block_stays(self):
        text = "$$\nn = 12 módulos\n$$\n12 módulos"
        self.assertEqual(self.say(text), "$$\nn = 12 módulos\n$$\ndoce (12) módulos")


if __name__ == "__main__":
    unittest.main()
