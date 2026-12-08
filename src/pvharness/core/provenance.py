"""Documentary provenance of inputs: where a value comes from. Pure: it receives data and returns findings.

A project keeps one provenance file per module, a mapping from the dotted path of an input to its origin::

    {"module.power": {"source": "datasheet", "document": "datasheet-name.pdf", "page": 4}}

Inputs keep their plain shape; the origin lives beside them. A module lists in its manifest the inputs that are
critical (``critical_inputs``, ``*`` for every item of a list); a critical input without a known origin is an open matter.
"""
SOURCES = ("datasheet", "standard", "survey", "measurement", "regulation", "user-choice", "fictitious-example")
DOCUMENTED = ("datasheet", "standard", "regulation")  # an origin that is a document names it and its page


def lookup(raw, path):
    """The value of a dotted path (list items by position), or None when the path does not exist."""
    node = raw
    for part in path.split("."):
        if isinstance(node, dict) and part in node:
            node = node[part]
        elif isinstance(node, list) and part.isdigit() and int(part) < len(node):
            node = node[int(part)]
        else:
            return None
    return node


def expand(raw, pattern):
    """Concrete paths of a pattern in which ``*`` stands for every item of a list (``candidates.*.pmax_w``)."""
    paths = [""]
    for part in pattern.split("."):
        if part != "*":
            paths = [f"{base}.{part}" if base else part for base in paths]
            continue
        paths = [f"{base}.{index}" if base else str(index)
                 for base in paths if isinstance(lookup(raw, base) if base else raw, list)
                 for index in range(len(lookup(raw, base) if base else raw))]
    return paths


def problems(entries, raw):
    """Faults of the provenance entries: wrong shape, unknown source, missing document or page, path not in the inputs."""
    if not isinstance(entries, dict):
        return ["provenance: expected an object mapping each input path to its origin"]
    found = []
    for path, entry in sorted(entries.items()):
        if lookup(raw, path) is None:
            found.append(f"provenance {path}: the input does not exist")
        if not isinstance(entry, dict) or entry.get("source") not in SOURCES:
            found.append(f"provenance {path}: source must be one of {', '.join(SOURCES)}")
            continue
        if entry["source"] in DOCUMENTED:
            if not isinstance(entry.get("document"), str) or not entry["document"]:
                found.append(f"provenance {path}: a {entry['source']} names its document")
            page = entry.get("page")
            if isinstance(page, bool) or not isinstance(page, int) or page < 1:
                found.append(f"provenance {path}: a {entry['source']} gives the page as a positive integer")
    return found


def open_matters(critical, entries, raw):
    """One open matter for each critical input that holds a value but has no valid origin."""
    valid = entries if isinstance(entries, dict) else {}
    return [f"input {path} has no documented origin (provenance)"
            for path in (concrete for pattern in critical for concrete in expand(raw, pattern))
            if lookup(raw, path) is not None and (path not in valid or any(
                message.startswith(f"provenance {path}:") for message in problems({path: valid[path]}, raw)))]
