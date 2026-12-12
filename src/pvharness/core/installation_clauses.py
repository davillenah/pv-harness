"""Wording a module chooses from the description of the installation.

A module may ship ``installation.<language>.json``: for a dimension of the installation, the clauses of each of its
values. ``undeclared`` names the option of a project that does not describe its installation; ``fallback`` names the
generic option used, and stated as an open matter, for a value without wording of its own.

A dimension named ``module:<id>`` is not a property of the installation but of the project: its options are
``present`` and ``absent`` according to whether that module is one of the modules the project runs. It lets a
sentence name a memo only when the memo is issued. Several modules may stand for the same memo: ``module:a|b`` is
present when any of them runs (the wind action of a roof and that of a ground array).

A dimension named ``count:<MARKER>`` has the options ``one`` and ``several`` according to whether the marker holds a
count of 1 or more than 1 (a sentence that changes when the project has several implantation areas).

A dimension may name ``several_from``, a marker holding a count: for a value above 1 each clause ``NAME_SEVERAL`` of the
chosen option replaces ``NAME`` (the wording of a layout of one row and that of a layout of several rows).

The dimension ``project:synthetic_data`` has the options ``yes`` and ``no``: a project with invented data must not
claim a real source for them.
"""
from pvharness.core import clauses
from pvharness.core.errors import ParameterError
from pvharness.core.installation import MESSAGES
from pvharness.core.storage import read_json

MODULE_PREFIX, PRESENT, ABSENT = "module:", "present", "absent"
COUNT_PREFIX = "count:"
SYNTHETIC_DIMENSION = "project:synthetic_data"
PLACEHOLDER_COUNTRY = "XX"  # the code the invented examples use: the generic wording is the intended one


SEVERAL_SUFFIX = "_SEVERAL"


def _several(wording, group, values):
    """The clauses of a count above one replace the ones of a single item."""
    marker = group.get("several_from")
    if not marker or not str(values.get(marker, "")).isdigit() or int(values[marker]) < 2:
        return {name: text for name, text in wording.items() if not name.endswith(SEVERAL_SUFFIX)}
    return {name[:-len(SEVERAL_SUFFIX)] if name.endswith(SEVERAL_SUFFIX) else name: text for name, text in wording.items()
            if name.endswith(SEVERAL_SUFFIX) or name + SEVERAL_SUFFIX not in wording}


def markers(manifest, installation, language, values, system_type="on-grid", modules_present=(), synthetic=False):
    """The clause markers for this installation and the open matters of the choice."""
    path = manifest.directory / f"installation.{language}.json"
    if not path.is_file():
        return {}, []
    wording, matters = {}, []
    for dimension, group in read_json(path).items():
        if dimension == SYNTHETIC_DIMENSION:
            wording.update(group["options"]["yes" if synthetic else "no"])
            continue
        if dimension.startswith(COUNT_PREFIX):
            several = str(values.get(dimension[len(COUNT_PREFIX):], "")).isdigit() and int(values[dimension[len(COUNT_PREFIX):]]) > 1
            wording.update(group["options"]["several" if several else "one"])
            continue
        if dimension.startswith(MODULE_PREFIX):
            present = any(name in modules_present for name in dimension[len(MODULE_PREFIX):].split("|"))
            wording.update(group["options"][PRESENT if present else ABSENT])
            continue
        value = getattr(installation, dimension) if installation else group["undeclared"]
        if not installation and dimension == "connection" and system_type != "on-grid":
            value = system_type
        if value not in group["options"]:
            if "fallback" not in group:
                raise ParameterError(f"{manifest.id}: there is no wording for {dimension} {value!r}")
            if not (dimension == "country" and value == PLACEHOLDER_COUNTRY):
                matters.append(MESSAGES[language]["generic"].format(value=value))
            value = group["fallback"]
        wording.update(group["options"][value])
        wording = _several(wording, group, values)
    return clauses.render(wording, values), matters
