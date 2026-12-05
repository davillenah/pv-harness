"""A project holds the data of one job; the engine and the modules hold none."""
from dataclasses import dataclass
from pathlib import Path

from pvharness.core.parameters import ParameterReader
from pvharness.core.storage import read_json

PROJECT_FILE = "project.json"


@dataclass(frozen=True)
class Project:
    id: str
    discipline: str
    modules: tuple
    imports: tuple
    plugin_directories: tuple
    publish: dict
    directory: Path

    @classmethod
    def load(cls, directory):
        directory = Path(directory).resolve()
        reader = ParameterReader(read_json(directory / PROJECT_FILE), "project")
        return cls(reader.text("id"), reader.text("discipline"), tuple(reader.raw("modules")),
                   tuple(directory / p for p in reader.raw("imports", [])),
                   tuple(directory / p for p in reader.raw("plugin_directories", [])),
                   reader.raw("publish", {}), directory)

    def inputs_path(self, module_id):
        return self.directory / "inputs" / f"{module_id}.json"

    def assets_path(self, module_id):
        """Static files (photos, drawings) that the module report references."""
        return self.directory / "assets" / module_id

    def translation_path(self, module_id, language):
        """Translated wording of the inputs of one module."""
        return self.directory / "inputs" / "i18n" / language / f"{module_id}.json"

    def translated_assets_path(self, module_id, language):
        return self.directory / "assets" / "i18n" / language / module_id

    @property
    def build_path(self):
        return self.directory / "build"
