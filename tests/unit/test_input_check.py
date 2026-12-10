import unittest

from pvharness.core import input_check
from pvharness.core.storage import read_json
from tests.support import ROOT


class InputCheckTest(unittest.TestCase):
    def test_every_example_matches_the_schemas(self):
        for path in (ROOT / "examples").glob("*/.pvharness/inputs/*.json"):
            self.assertEqual(input_check.mismatches(path.stem, read_json(path)), [], str(path.relative_to(ROOT)))

    def test_an_unknown_key_is_named(self):
        raw = read_json(ROOT / "examples" / "ground-mounted" / ".pvharness" / "inputs" / "electrical-design.json")
        found = input_check.mismatches("electrical-design", dict(raw, ac=dict(raw["ac"], earthing_sistem="TT")))
        self.assertTrue(any("earthing_sistem" in message for message in found))

    def test_a_module_without_schema_is_not_checked(self):
        self.assertEqual(input_check.mismatches("not-a-module", {}), [])


if __name__ == "__main__":
    unittest.main()
