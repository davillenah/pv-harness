"""Shared fixtures."""
import copy
import json
import shutil
import unittest
from pathlib import Path

from pvharness.core.errors import DataSourceError

ROOT = Path(__file__).resolve().parents[1]
REFERENCE_PROJECT = ROOT / "projects" / "reference-project"
GOLDEN = ROOT / "tests" / "golden" / "files"
GOLDEN_EN = ROOT / "tests" / "golden" / "files-en"
MODULES = ("solar-resource", "module-selection", "array-layout", "wind-action", "shading", "shading-wallace",
           "inverter-selection", "dc-design", "ac-design", "sizing-production", "economic-evaluation",
           "regulatory-compliance", "consolidated-report",
           "equipment-lists", "technical-specification")


def require_reference_project():
    """Project data is private and not versioned: tests that need it are skipped without it."""
    if not (REFERENCE_PROJECT / "project.json").is_file():
        raise unittest.SkipTest("reference project not available")


def raw_inputs(module_id):
    """A private copy of the reference inputs, safe to modify in a test."""
    require_reference_project()
    path = REFERENCE_PROJECT / "inputs" / f"{module_id}.json"
    return copy.deepcopy(json.loads(path.read_text(encoding="utf-8")))


def copy_project(destination):
    require_reference_project()
    target = Path(destination) / "project"
    shutil.copytree(REFERENCE_PROJECT, target, ignore=shutil.ignore_patterns("build", "simulaciones", "simulations"))
    edit_json(target / "project.json", lambda d: d.update(publish={}))
    return target


def edit_json(path, change):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    change(data)
    Path(path).write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")


class ReplayTransport:
    """Offline stand-in for PVGIS: answers any plane with the recorded reference responses."""

    def __init__(self):
        require_reference_project()
        records = [json.loads(p.read_text(encoding="utf-8")) for p in (REFERENCE_PROJECT / ".pvharness" / "cache").glob("*.json")]
        self.horizontal = next(r["response"] for r in records if "angle=0&" in r["request"])
        self.plane = next(r["response"] for r in records if "angle=0&" not in r["request"])
        self.requests = []

    def get_json(self, url):
        self.requests.append(url)
        if "raddatabase" not in url:
            raise DataSourceError("unexpected request")
        return self.horizontal if "angle=0&" in url else self.plane
