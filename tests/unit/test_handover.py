import json
import tempfile
import unittest
from pathlib import Path

from pvharness.contracts.envelope import Envelope, Output, load_envelope
from pvharness.core.errors import ContractError
from pvharness.core.handover import select, write_handover
from pvharness.core.project import Project
from pvharness.core.registry import Registry
from pvharness.core.storage import write_json
from pvharness.shared.allowance import Allowance
from pvharness.shared.geometry import Geometry, layout, placements
from pvharness.shared.orientation import Portrait
from tests.support import ROOT


class Candidate:
    length_m, width_m, pmax_w = 2.0, 1.0, 500


def exchange():
    envelope = Envelope.create("photovoltaic", "p", "m", "1.0.0", [Output("a.b", 1, "-"), Output("a.c", 2, "m")])
    return {"modules": [envelope.to_dict()]}


class HandoverTest(unittest.TestCase):
    def test_only_the_requested_outputs_in_a_valid_envelope(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            write_json(root / ".pvharness" / "build" / "exchange.json", exchange())
            write_json(root / "profile.json", {"consumer": "cad", "outputs": ["a.c"]})
            project = Project("p", "photovoltaic", (), (), (), {}, root)
            target = write_handover(project, root / "profile.json")
            envelope = load_envelope(json.loads(target.read_text(encoding="utf-8")))
            self.assertEqual((envelope.module, envelope.values()), ("design-handover", {"a.c": 2}))

    def test_invented_data_is_refused_unless_the_exercise_is_declared_fictitious(self):
        invented = dict(exchange(), synthetic_data=True)
        with self.assertRaisesRegex(ContractError, "invented"):
            select(invented, ["a.b"])
        self.assertEqual(["a.b"], [o.name for o in select(invented, ["a.b"], allow_synthetic=True)])

    def test_an_optional_output_goes_out_only_when_published(self):
        names = [o.name for o in select(exchange(), ["a.b"], optional=["a.c", "a.absent"])]
        self.assertEqual(["a.b", "a.c"], names)

    def test_an_output_that_may_be_omitted_keeps_its_place_and_its_absence_is_no_error(self):
        wanted = ["a.c", "a.z", "a.b"]
        self.assertEqual(["a.c", "a.b"], [o.name for o in select(exchange(), wanted, may_omit=["a.z"])])
        with self.assertRaisesRegex(ContractError, "a.z"):
            select(exchange(), wanted)

    def test_a_datum_that_may_not_be_omitted_is_still_named_when_another_may(self):
        with self.assertRaisesRegex(ContractError, "a.y") as raised:
            select(exchange(), ["a.b", "a.y", "a.z"], may_omit=["a.z"])
        self.assertNotIn("a.z", str(raised.exception))

    def test_the_cad_bim_profile_leaves_the_electrical_design_optional_and_the_geometry_required(self):
        profile = json.loads((ROOT / "handoffs" / "cad-bim.json").read_text(encoding="utf-8"))
        omit = set(profile["may_omit"])
        self.assertLessEqual(omit, set(profile["outputs"]))
        self.assertTrue(all(n.split(".")[0] in ("inverter", "dc", "ac", "grid", "load") for n in omit))
        for name in ("layout.placements", "layout.frame", "pv_module.datasheet", "array.tilt", "array.azimuth", "site.mount_height"):
            self.assertIn(name, profile["outputs"])
            self.assertNotIn(name, omit)

    def test_a_missing_datum_is_named(self):
        with self.assertRaisesRegex(ContractError, "a.z"):
            select(exchange(), ["a.b", "a.z"])

    def test_the_profile_asks_only_for_published_names(self):
        registry = Registry.discover()
        published = {name for module in registry.ids() for name in registry.get(module).publishes}
        profile = json.loads((ROOT / "handoffs" / "cad-bim.json").read_text(encoding="utf-8"))
        self.assertEqual(set(profile["outputs"] + profile.get("optional", [])) - published, set())
        self.assertLessEqual({"layout.placements", "dc.strings"}, set(profile["outputs"]))


class PlacementTest(unittest.TestCase):
    GEOMETRY = Geometry(10.0, 2.5, 0.02, 0.4, 1, 0, "roof", Allowance(0.5, 4.0, 0.1, 1, 0.7))

    def test_every_module_is_placed_once_inside_the_row_without_overlap(self):
        result = layout(Candidate(), Portrait(), self.GEOMETRY, 10)
        placed = placements(result, self.GEOMETRY, 90.0)
        self.assertEqual(len(placed), result.count)
        self.assertEqual([p["module"] for p in placed][:2], ["M001", "M002"])
        along = [p["along_m"] for p in placed]
        self.assertTrue(all(b - a >= result.along_m - 1e-6 for a, b in zip(along, along[1:])))
        self.assertGreaterEqual(along[0] - result.along_m / 2, 0)
        self.assertLessEqual(along[-1] + result.along_m / 2, self.GEOMETRY.length_m)

    def test_bearing_turns_the_row(self):
        result = layout(Candidate(), Portrait(), self.GEOMETRY, 10)
        east_row, north_row = (placements(result, self.GEOMETRY, b)[0] for b in (90.0, 0.0))
        self.assertAlmostEqual(east_row["east_m"], north_row["north_m"], 3)
        self.assertAlmostEqual(east_row["north_m"], 0, 3)


if __name__ == "__main__":
    unittest.main()
