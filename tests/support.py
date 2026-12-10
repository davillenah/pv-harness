"""Shared fixtures."""
import copy
import json
import shutil
import unittest
from pathlib import Path

from pvharness.core.errors import DataSourceError
from pvharness.core.project import home

ROOT = Path(__file__).resolve().parents[1]
REFERENCE_PROJECT = ROOT / "projects" / "reference-project"
GOLDEN = ROOT / "tests" / "golden" / "files"
GOLDEN_EN = ROOT / "tests" / "golden" / "files-en"
MODULES = ("solar-resource", "design-basis", "module-fit", "module-selection", "array-layout", "wind-action", "shading", "shading-wallace",
           "electrical-design", "energy-yield", "economic-evaluation",
           "regulatory-compliance", "consolidated-report",
           "equipment-lists", "technical-specification")


def require_reference_project():
    """Project data is private and not versioned: tests that need it are skipped without it."""
    if not (home(REFERENCE_PROJECT) / "project.json").is_file():
        raise unittest.SkipTest("reference project not available")


def raw_inputs(module_id):
    """A private copy of the reference inputs, safe to modify in a test."""
    require_reference_project()
    path = home(REFERENCE_PROJECT) / "inputs" / f"{module_id}.json"
    return copy.deepcopy(json.loads(path.read_text(encoding="utf-8")))


# former memos that are now a part of a composite memo: (composite module, section of its inputs)
PARTS = {"inverter-selection": ("electrical-design", "inverter"), "dc-design": ("electrical-design", "dc"),
         "earthing-protection": ("electrical-design", "earthing"), "ac-design": ("electrical-design", "ac"),
         "site-losses": ("energy-yield", "site"), "row-shading": ("energy-yield", "rows"),
         "sizing-production": ("energy-yield", "production")}


def raw_part(section, module="electrical-design"):
    """A private copy of one section of the inputs of a composite memo."""
    return raw_inputs(module)[section]


def raw_selection():
    """Inputs of the module selection together with the design basis and the candidates it reads."""
    data = raw_inputs("module-selection")
    data.update(raw_inputs("design-basis"))
    data.update(raw_inputs("module-fit"))
    return data


def parse_selection(data):
    """Parameters of the module selection with the design basis in force, as the study receives them."""
    from dataclasses import replace
    from pvharness.modules.module_selection import parameters
    from pvharness.shared import basis, catalogue
    from pvharness.core.parameters import ParameterReader
    data = dict(data)
    base = ParameterReader({k: data.pop(k) for k in ("geometry", "conditions")}, "design-basis")
    candidates = catalogue.parse_candidates(ParameterReader({"candidates": data.pop("candidates")}, "module-fit"),
                                            "module-fit")
    return replace(parameters.parse(data), geometry=basis.geometry(base.section("geometry")),
                   conditions=basis.conditions(base.section("conditions")), candidates=candidates)


def copy_project(destination):
    require_reference_project()
    target = Path(destination) / "project"
    shutil.copytree(REFERENCE_PROJECT, target, ignore=shutil.ignore_patterns("build", "simulaciones", "simulations"))
    edit_json(home(target) / "project.json", lambda d: d.update(publish={}))
    return target


def edit_inputs(project_home, module, change):
    """Edit the inputs of a module; a part of the integrated electrical design is a section of its file."""
    if module in PARTS:
        composite, section = PARTS[module]
        edit_json(Path(project_home) / "inputs" / f"{composite}.json", lambda d: change(d[section]))
    else:
        edit_json(Path(project_home) / "inputs" / f"{module}.json", change)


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


def fits_of(parameters, tilt_deg, orientations=None):
    """Layouts of every candidate as the module fit measures them (identifier -> orientation -> layout)."""
    from pvharness.modules.module_fit import domain
    from pvharness.shared.orientation import ORIENTATIONS
    return domain.fit_all(parameters.candidates, parameters.geometry, tilt_deg, orientations or ORIENTATIONS)


def selection_requirements(parameters, tilt_deg, **extra):
    """What the studies before the module selection publish, built from its parameters."""
    from dataclasses import asdict
    from pvharness.modules.design_basis.module import geometry_data
    from pvharness.modules.module_fit import domain
    from pvharness.shared import catalogue
    return {"structure.geometry": geometry_data(parameters.geometry), "design.conditions": asdict(parameters.conditions),
            "catalogue.modules": catalogue.to_data(parameters.candidates),
            "fit.modules": domain.to_data(fits_of(parameters, tilt_deg)), "array.tilt": tilt_deg, **extra}
