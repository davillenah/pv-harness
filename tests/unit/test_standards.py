import math
import unittest

from pvharness.core.errors import KnowledgeError
from pvharness.knowledge.standards import Standards
from tests.support import ROOT

STANDARDS = Standards(ROOT / "knowledge" / "standards")
CODE = "cirsoc-102-25"


def rows(ident, grid=0):
    return STANDARDS.table(CODE, ident)["grids"][grid]["rows"]


class StructureTest(unittest.TestCase):
    def test_every_table_is_well_formed_and_says_where_it_comes_from(self):
        for name in STANDARDS.names():
            info = STANDARDS.info(name)
            for table in STANDARDS.tables(name):
                with self.subTest(table=table["id"]):
                    self.assertEqual(table["source"]["file"], info["source_file"])
                    self.assertTrue(all(0 < p <= info["pages"] for p in table["source"]["pages"]))
                    for grid in table["grids"]:
                        self.assertTrue(grid["rows"])
                        self.assertEqual({len(r) for r in grid["rows"]}, {len(grid["columns"])})

    def test_search_and_unknown_names(self):
        self.assertIn("figure-4.5-7", [t["id"] for _, t in STANDARDS.search(["solar", "roof"])])
        with self.assertRaises(KnowledgeError):
            STANDARDS.table(CODE, "absent")


class TranscriptionTest(unittest.TestCase):
    """The transcribed values must agree with the relations the standard itself states."""

    def test_exposure_coefficients_follow_their_formula(self):
        constants = {r[0]: (r[1], r[2]) for r in rows("table-1.9-1")}
        for height, *values in rows("table-1.13-1"):
            for exposure, value in zip("BCD", values):
                alpha, zg = constants[exposure]
                self.assertAlmostEqual(2.41 * (height / zg) ** (2 / alpha), value, delta=0.011, msg=(height, exposure))

    def test_city_speeds_follow_the_ratios_between_return_periods(self):
        for city, first, second, third in rows("figure-1.5-1d"):
            self.assertAlmostEqual(first / second, math.sqrt(0.87), delta=0.004, msg=city)
            self.assertAlmostEqual(third / second, math.sqrt(1.15), delta=0.004, msg=city)

    def test_altitude_factor_follows_its_formula(self):
        for altitude, factor in rows("table-1.12-1"):
            self.assertAlmostEqual(math.exp(-0.000119 * altitude), factor, delta=0.0075)

    def test_component_coefficients_do_not_grow_with_the_effective_area(self):
        for ident in ("figure-5.5-1", "figure-5.5-2", "figure-5.5-3"):
            table = rows(ident)
            for start in range(0, len(table), 3):
                for column in range(2, len(table[start])):
                    sizes = [abs(table[start + n][column]) for n in range(3)]
                    self.assertEqual(sizes, sorted(sizes, reverse=True), msg=(ident, table[start][0], column))

    def test_piecewise_roof_and_wall_coefficients_are_continuous(self):
        for number in range(1, 9):
            segments = {}
            for case, zone, start, end, a, b in rows(f"table-C5.3-{number}"):
                segments.setdefault((case, zone), []).append((start, end, a, b))
            for key, pieces in segments.items():
                for (_, boundary, a1, b1), (start, _, a2, b2) in zip(pieces, pieces[1:]):
                    self.assertEqual(boundary, start)
                    self.assertAlmostEqual(a1 + b1 * math.log10(boundary), a2 + b2 * math.log10(start), delta=0.011,
                                           msg=(number, key, boundary))

    def test_simplified_building_pressures_grow_with_the_square_of_speed(self):
        table = rows("table-2.5-2")
        for column, floor in ((1, 0), (2, 0), (3, 750)):
            factor = abs(table[-1][column]) / table[-1][0] ** 2
            for row in table:
                self.assertAlmostEqual(max(factor * row[0] ** 2, floor), abs(row[column]), delta=3, msg=(row[0], column))

    def test_simplified_component_pressures_grow_with_the_square_of_speed(self):
        misprint = {("enclosed_and_partially_open", "2", 1, "negative", "V_42.9")}
        for grid in STANDARDS.table(CODE, "table-5.13-2")["grids"]:
            speeds = grid["columns"][3:]
            for zone, area, sign, *values in grid["rows"]:
                factor = abs(values[-1]) / float(speeds[-1][2:]) ** 2
                for speed, value in zip(speeds, values):
                    key = (grid["name"], zone, area, sign, speed)
                    if key not in misprint:
                        expected = max(factor * float(speed[2:]) ** 2, 800)
                        self.assertAlmostEqual(expected, abs(value), delta=3, msg=key)

    def test_roof_and_wall_expressions_match_the_curves_of_the_figures(self):
        for number, zone, sign, small, large in rows("figures-5.3-1-and-5.3-2"):
            pieces = [r[2:] for r in rows(f"table-C5.3-{number}") if (r[0], r[1]) == (sign, zone)]
            first, last = pieces[0], pieces[-1]
            self.assertAlmostEqual(first[2] + first[3] * math.log10(first[1]), small, delta=0.011, msg=(number, zone, sign))
            self.assertAlmostEqual(last[2] + last[3] * math.log10(last[0]), large, delta=0.011, msg=(number, zone, sign))


class CompletenessTest(unittest.TestCase):
    """Gaps found by the review of the transcriptions must not come back."""

    def test_wind_speed_maps_cover_every_risk_category(self):
        categories = " ".join(r[2] for r in rows("figures-1.5-1-maps") if r[2])
        for category in ("I", "II", "III", "IV"):
            self.assertIn(category, categories.split())

    def test_cross_reference_lists_every_table_of_the_previous_edition(self):
        listed = {r[0] for r in rows("cross-reference-2005-2025")}
        expected = {f"Table {n}" for n in (1, 2, "3A", 4, 5, 6, 7, 8, 9, 10, 11, 12, 13)}
        self.assertEqual(expected - listed, set())


if __name__ == "__main__":
    unittest.main()
