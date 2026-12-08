import json
import tempfile
import unittest
from pathlib import Path

from pvharness.core.errors import ManifestError
from pvharness.core.registry import load_manifest
from tests.support import ROOT

SOURCE = ROOT / "src" / "pvharness" / "modules" / "module_fit"


def manifest_with(maturity):
    data = json.loads((SOURCE / "manifest.json").read_text(encoding="utf-8"))
    if maturity is not None:
        data["maturity"] = maturity
    folder = Path(tempfile.mkdtemp())
    (folder / data["template"]).write_text("x", encoding="utf-8")
    (folder / "manifest.json").write_text(json.dumps(data), encoding="utf-8")
    return folder / "manifest.json"


class MaturityTest(unittest.TestCase):
    def test_a_manifest_without_the_key_counts_as_production(self):
        self.assertEqual(load_manifest(manifest_with(None)).maturity, "production")

    def test_the_declared_level_is_read(self):
        self.assertEqual(load_manifest(manifest_with("draft")).maturity, "draft")

    def test_an_unknown_level_is_refused(self):
        with self.assertRaises(ManifestError):
            load_manifest(manifest_with("beta"))


if __name__ == "__main__":
    unittest.main()
