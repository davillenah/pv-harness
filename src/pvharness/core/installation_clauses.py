"""Wording a module chooses from the description of the installation.

A module may ship ``installation.<language>.json``: for a dimension of the installation, the clauses of each of its
values. ``undeclared`` names the option of a project that does not describe its installation; ``fallback`` names the
generic option used, and stated as an open matter, for a value without wording of its own.
"""
from pvharness.core import clauses
from pvharness.core.errors import ParameterError
from pvharness.core.installation import MESSAGES
from pvharness.core.storage import read_json


def markers(manifest, installation, language, values, system_type="on-grid"):
    """The clause markers for this installation and the open matters of the choice."""
    path = manifest.directory / f"installation.{language}.json"
    if not path.is_file():
        return {}, []
    wording, matters = {}, []
    for dimension, group in read_json(path).items():
        value = getattr(installation, dimension) if installation else group["undeclared"]
        if not installation and dimension == "connection" and system_type != "on-grid":
            value = system_type
        if value not in group["options"]:
            if "fallback" not in group:
                raise ParameterError(f"{manifest.id}: there is no wording for {dimension} {value!r}")
            matters.append(MESSAGES[language]["generic"].format(value=value))
            value = group["fallback"]
        wording.update(group["options"][value])
    return clauses.render(wording, values), matters
