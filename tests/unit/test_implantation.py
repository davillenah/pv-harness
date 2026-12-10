import math
import unittest

from pvharness.core import clauses
from pvharness.core.errors import ParameterError
from pvharness.core.parameters import ParameterReader
from pvharness.modules.electrical_design.dc import domain as dc
from pvharness.shared import implantation
from pvharness.shared.allowance import Allowance
from pvharness.shared.geometry import Geometry


class Module:
    length_m, width_m, pmax_w = 2.0, 1.0, 500


GEOMETRY = Geometry(10.0, 2.5, 0.02, 0.4, 1, 3, "any", Allowance(0.2, 20.0, 0.05, 0, 0.0))


def area(**changes):
    base = dict(id="A", name="n", origin_east_m=0, origin_north_m=0, row_bearing_deg=90, length_m=10, width_m=2.5)
    base.update(changes)
    return base


def place(*areas):
    parsed = implantation.parse(ParameterReader(dict(areas=list(areas)), "implantation"))
    return implantation.place(parsed, Module, "Portrait", GEOMETRY, 0.0)


class AutomaticAreaTest(unittest.TestCase):
    def test_areas_are_filled_and_numbered_continuously(self):
        first, second = place(area(), area(id="B", origin_north_m=20, length_m=5, orientation="landscape"))
        self.assertEqual((len(first.placements), second.orientation), (9, "Landscape"))
        self.assertEqual(second.placements[0]["module"], "M010")
        self.assertAlmostEqual(second.placements[0]["north_m"], 20, 3)

    def test_excluded_zones_stay_empty(self):
        zone = dict(name="skylight", along_m=5, across_m=0, length_m=2, width_m=1)
        result = place(area(exclusions=[zone]))[0]
        self.assertEqual(len(result.placements) + result.excluded, 9)
        self.assertTrue(all(abs(p["along_m"] - 5) * 2 >= 1 + 2 - 1e-6 for p in result.placements))


class ManualAreaTest(unittest.TestCase):
    def manual(self, *positions, **changes):
        modules = [dict(along_m=a, across_m=c) for a, c in positions]
        return place(area(mode="manual", modules=modules, **changes))[0]

    def test_positions_are_kept_as_given(self):
        result = self.manual((1, 0), (4, 0))
        self.assertEqual([p["along_m"] for p in result.placements], [1, 4])

    def test_wrong_positions_are_rejected(self):
        zone = dict(name="vent", along_m=1, across_m=0, length_m=1, width_m=1)
        for positions, changes, message in (((1, 0), {"length_m": 1}, "outside"), ((1, 0), {"exclusions": [zone]}, "vent")):
            with self.subTest(message=message), self.assertRaisesRegex(ParameterError, message):
                self.manual(positions, **changes)
        with self.assertRaisesRegex(ParameterError, "overlaps"):
            self.manual((1, 0), (1.5, 0))

    def test_a_surface_with_its_own_tilt_projects_its_modules_with_it(self):
        flat, steep = (place(area(**plane))[0].placements[0] for plane in ({}, dict(tilt_deg=60)))
        self.assertAlmostEqual(steep["size_across_m"], flat["size_across_m"] / 2, places=3)


class CableRunTest(unittest.TestCase):
    def test_runs_follow_the_real_positions(self):
        site = dc.Site(None, None, (), 1.0, 10.0, 1.25, (("A", 4.0, 3.0), ("B", 0.0, -2.0)), 90.0)
        self.assertEqual([round(v, 6) for v in dc.string_ends(site, 1.0, 1, 2)], [6.0, 3.0])


class ClauseTest(unittest.TestCase):
    def test_clauses_quote_markers_and_lists_become_bullets(self):
        raw = dict(output_text=dict(clauses=dict(one="{N} items", many=["a {N}", "b"])))
        markers = clauses.with_clauses(raw, {"N": "3"})
        self.assertEqual((markers["CLAUSE_ONE"], markers["CLAUSE_MANY"]), ("3 items", "- a 3\n- b"))

    def test_unknown_field_is_named(self):
        with self.assertRaisesRegex(ParameterError, "MISSING"):
            clauses.render(dict(x="{MISSING}"), {})


if __name__ == "__main__":
    unittest.main()
