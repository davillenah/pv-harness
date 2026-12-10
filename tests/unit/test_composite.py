"""The generic composite memo: parts in order, prefixed markers, optional parts and joined open matters."""
import json
import tempfile
import unittest
from pathlib import Path

from pvharness.contracts.envelope import Output
from pvharness.core.composite import CompositeModule, Part
from pvharness.core.errors import ManifestError, ParameterError
from pvharness.core.module import Module
from pvharness.core.registry import load_manifest


class Double(Module):
    """Publishes twice what it reads, or its own value when it reads nothing."""

    def __init__(self, reads, name):
        self.reads, self.name = reads, name

    def parse(self, raw):
        return raw.get("value", 1.0)

    def compute(self, parameters, requirements):
        return 2 * requirements.get(self.reads, parameters)

    def outputs(self, parameters, results):
        return [Output(self.name, results, "-")]

    def markers(self, parameters, results):
        return {"VALUE": str(results)}

    def serialize(self, parameters, results):
        return {"value": results}

    def blockers(self, parameters, results):
        return [f"{self.name} open"]


class Memo(CompositeModule):
    ID = "memo"
    PARTS = (Part("first", "A_", Double("none.value", "first.value")),
             Part("second", "B_", Double("first.value", "second.value"), optional=True))

    def absent_markers(self, part, results):
        return {"VALUE": "-"}


class CompositeTest(unittest.TestCase):
    def test_each_part_reads_what_the_earlier_ones_publish(self):
        memo = Memo()
        p = memo.parse({"first": {"value": 3.0}, "second": {}})
        results = memo.compute(p, {})
        self.assertEqual([o.value for o in memo.outputs(p, results)], [6.0, 12.0])
        self.assertEqual(memo.markers(p, results), {"A_VALUE": "6.0", "B_VALUE": "12.0"})
        self.assertEqual(memo.serialize(p, results), {"first": {"value": 6.0}, "second": {"value": 12.0}})
        self.assertEqual(memo.blockers(p, results), ["first.value open", "second.value open"])

    def test_an_optional_part_that_is_not_given_fills_its_markers_from_the_memo(self):
        memo = Memo()
        p = memo.parse({"first": {}})
        results = memo.compute(p, {})
        self.assertFalse(results.has("second"))
        self.assertEqual(memo.markers(p, results)["B_VALUE"], "-")

    def test_a_required_or_unknown_section_is_named(self):
        with self.assertRaisesRegex(ParameterError, "memo: give the section 'first'"):
            Memo().parse({})
        with self.assertRaisesRegex(ParameterError, "memo: unknown sections third"):
            Memo().parse({"first": {}, "third": {}})


class DeferredTest(unittest.TestCase):
    def test_a_deferred_output_must_be_published_and_omittable(self):
        with tempfile.TemporaryDirectory() as temp:
            directory = Path(temp)
            (directory / "template.md").write_text("x", encoding="utf-8")
            data = {"id": "m", "version": "1", "title": "t", "entry_point": "a:b", "template": "template.md",
                    "requires": [], "publishes": ["a.b"], "deferred": ["a.b"]}
            (directory / "manifest.json").write_text(json.dumps(data), encoding="utf-8")
            with self.assertRaisesRegex(ManifestError, "deferred"):
                load_manifest(directory / "manifest.json")
            data["may_omit"] = ["a.b"]
            (directory / "manifest.json").write_text(json.dumps(data), encoding="utf-8")
            self.assertEqual(load_manifest(directory / "manifest.json").deferred, ("a.b",))


if __name__ == "__main__":
    unittest.main()
