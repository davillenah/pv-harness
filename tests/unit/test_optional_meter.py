"""CHG-250: an installation without export control has no meter nor current transformers."""
import copy
import json
import unittest
from dataclasses import replace

from pvharness.core import language
from pvharness.core.errors import ParameterError
from pvharness.knowledge import cable_tables
from pvharness.modules.electrical_design.ac import domain, parameters
from pvharness.modules.electrical_design.ac.module import ct_ratio
from pvharness.modules.electrical_design.ac.presenter import _words
from tests.support import ROOT

EXAMPLE = ROOT / "examples" / "ground-mounted" / ".pvharness" / "inputs" / "electrical-design.json"


def example_ac():
    return json.loads(EXAMPLE.read_text(encoding="utf-8"))["ac"]

SOURCE = domain.Source(2, 45.5, 50, 400, 240)


def parse(raw):
    return replace(parameters.parse(raw), tables=cable_tables.load_feeder())


def without_control(value=False):
    raw = copy.deepcopy(example_ac())
    raw["metering"]["export_control"] = value
    return raw


class OptionalMeterTest(unittest.TestCase):
    def test_without_export_control_no_transformer_is_sized(self):
        p = parse(without_control())
        study = domain.run(p, SOURCE)
        self.assertIsNone(study.ct_primary_a)
        self.assertIsNone(ct_ratio(p, study))

    def test_a_load_beyond_the_list_no_longer_stops_the_design(self):
        study = domain.run(parse(without_control()), domain.Source(2, 45.5, 50, 400, 2000))
        self.assertIsNone(study.ct_primary_a)

    def test_the_meter_is_sized_when_the_key_is_absent(self):
        p = parse(example_ac())
        self.assertRegex(ct_ratio(p, domain.run(p, SOURCE)), r"^\d+/5$")

    def test_the_key_must_be_true_or_false(self):
        with self.assertRaises(ParameterError):
            parameters.parse(without_control("no"))

    def test_the_memo_says_why_there_is_no_meter_in_both_languages(self):
        for code in ("es", "en"):
            with self.subTest(language=code), language.use(code):
                self.assertIn("120", _words("no_metering").format(ac="120"))


if __name__ == "__main__":
    unittest.main()
