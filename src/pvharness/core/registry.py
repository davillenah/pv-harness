"""Plugin discovery: any directory holding a ``manifest.json`` is a module."""
import importlib
import sys
from dataclasses import dataclass, field
from pathlib import Path

from pvharness.core import documents
from pvharness.core.errors import ManifestError
from pvharness.core.installation import check_constraints
from pvharness.core.language import DEFAULT
from pvharness.core.module import Module
from pvharness.core.storage import read_json

BUILTIN_MODULES = Path(__file__).resolve().parents[1] / "modules"
MATURITY = ("draft", "validated", "production")  # a delivery uses only modules in production
REQUIRED_KEYS = ("id", "version", "title", "entry_point", "template", "requires", "publishes")


@dataclass(frozen=True)
class Manifest:
    id: str
    version: str
    title: str
    entry_point: str
    template: Path
    requires: tuple
    publishes: tuple
    directory: Path
    optional: tuple = ()  # outputs used when some module of the project publishes them
    systems: tuple = ()  # system types the module applies to; empty: all
    delivery: dict = field(default_factory=dict)  # language -> (folder, document) in a simulation
    installation: dict = field(default_factory=dict)  # method and wording constraints
    reference_structure_only: bool = False  # the method ignores areas defined by the user
    may_omit: tuple = ()  # outputs left unpublished when there is no method for them
    question: str = ""  # the one question of engineering the module answers
    maturity: str = "production"  # a module without the key predates it and counts as production
    critical_inputs: tuple = ()  # dotted paths of inputs that must carry a documented origin (provenance)
    deferred: tuple = ()  # outputs published only when no other module of the project publishes them

    def template_for(self, language, prefix=""):
        """The template of the language.

        Every language has its own file, ``template.<language>.md``. A project may choose a set of
        templates by prefix (``AR-template.es.md``); a module without that set keeps its default template.
        """
        stem = self.template.stem.removesuffix(f".{DEFAULT}")
        path = self.template.with_name(f"{stem}.{language}{self.template.suffix}")
        chosen = path.with_name(prefix + path.name)
        if prefix and chosen.is_file():
            path = chosen
        if not path.is_file():
            raise ManifestError(f"{self.id}: there is no {language!r} template")
        return path

    def create(self):
        """Instantiate the module class named ``package.module:Class``."""
        module_name, _, class_name = self.entry_point.partition(":")
        try:
            cls = getattr(importlib.import_module(module_name), class_name)
        except (ImportError, AttributeError) as error:
            raise ManifestError(f"{self.id}: cannot load entry point {self.entry_point!r}: {error}") from error
        if not (isinstance(cls, type) and issubclass(cls, Module)):
            raise ManifestError(f"{self.id}: {self.entry_point} is not a Module")
        return cls()


def load_manifest(path):
    data = read_json(path)
    missing = [key for key in REQUIRED_KEYS if key not in data]
    if missing:
        raise ManifestError(f"{path}: missing keys {', '.join(missing)}")
    directory = Path(path).parent
    template = directory / data["template"]
    if not template.is_file():
        raise ManifestError(f"{data['id']}: template not found: {template}")
    if data.get("maturity", "production") not in MATURITY:
        raise ManifestError(f"{data['id']}: maturity must be one of {', '.join(MATURITY)}")
    deferred = tuple(data.get("deferred", ()))
    if set(deferred) - (set(data["publishes"]) & set(data.get("may_omit", ()))):
        raise ManifestError(f"{data['id']}: a deferred output must be published and may be omitted")
    problem = check_constraints(data.get("installation", {}))
    if problem:
        raise ManifestError(f"{data['id']}: {problem}")
    return Manifest(data["id"], data["version"], data["title"], data["entry_point"], template,
                    tuple(data["requires"]), tuple(data["publishes"]), directory,
                    tuple(data.get("optional", ())), tuple(data.get("systems", ())),
                    {k: tuple(v) for k, v in data.get("delivery", {}).items()}, data.get("installation", {}),
                    bool(data.get("reference_structure_only", False)), tuple(data.get("may_omit", ())),
                    data.get("question", ""), data.get("maturity", "production"),
                    tuple(data.get("critical_inputs", ())), deferred)


class Registry:
    """Catalogue of the available modules, built-in plus external plugin directories."""

    def __init__(self):
        self._manifests = {}
        self.documents = []  # the memos delivered to the user, written from the markers of several modules

    @classmethod
    def discover(cls, *plugin_directories):
        registry = cls()
        registry.add_directory(BUILTIN_MODULES)
        registry.add_documents(documents.discover())
        for directory in plugin_directories:
            parent = str(Path(directory).resolve())
            if parent not in sys.path:
                sys.path.append(parent)
            registry.add_directory(parent)
        return registry

    def add_directory(self, directory):
        for path in sorted(Path(directory).glob("*/manifest.json")):
            self.register(load_manifest(path))

    def add_documents(self, found):
        known = {d.id for d in self.documents} | set(self._manifests)
        for document in found:
            if document.id in known:
                raise ManifestError(f"duplicated id: {document.id}")
            unknown = [m for m in document.modules if m not in self._manifests]
            if unknown:
                raise ManifestError(f"{document.id}: unknown modules {', '.join(unknown)}")
            known.add(document.id)
            self.documents.append(document)

    def register(self, manifest):
        if manifest.id in self._manifests:
            raise ManifestError(f"duplicated module id: {manifest.id}")
        self._manifests[manifest.id] = manifest

    def get(self, module_id):
        try:
            return self._manifests[module_id]
        except KeyError as error:
            document = next((d for d in self.documents if d.id == module_id), None)
            if document is not None:
                return document
            raise ManifestError(f"unknown module: {module_id}") from error

    def ids(self):
        return sorted(self._manifests)
