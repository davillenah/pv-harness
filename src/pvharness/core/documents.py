"""Documents: the memos delivered to the user, each one written from the markers of several modules.

A module calculates; a document only writes. The modules run in dependency order and each one keeps its markers
(``markers.json`` in its build), so a document can quote modules that run at different moments of the pipeline (the
solar memo quotes the layout, which needs the module chosen in the electrical memo). A document declares its parts: a
module and the prefix its markers take in the document template. A part may also declare sections: a section template
written with the markers of that part only, quoted in the document by one marker. When a part did not run for this
installation, its sections and prefixed markers take the text of ``absent.<language>.json`` (an object
``{"text": ..., "unless": [modules]}`` gives nothing when one of those modules ran); a document is issued when
the parts it requires ran (by default its first part). A module that belongs to a document is not delivered on its own.

Documents live in ``src/pvharness/documents/<folder>/``: ``document.json``, ``template.<language>.md``,
``sections/<name>.<language>.md`` and ``absent.<language>.json``. Templates hold only markers.
"""
import re
import shutil
from dataclasses import dataclass, field
from pathlib import Path

from pvharness.core import templating
from pvharness.core.errors import ManifestError, TemplateError
from pvharness.core.storage import read_json, read_text, write_json, write_text

BUILTIN_DOCUMENTS = Path(__file__).resolve().parents[1] / "documents"
MARKERS_FILE = "markers.json"
REPORT_FILE = "report.md"
ASSET = re.compile(r"\./assets/([\w.\-]+)")
CAPTION = re.compile(r"^(Figura|Figure|Tabla|Table) (\d+|\x01[^\x02]*\x02)\.", re.M)
CAPTION_BLOCK = '::: {custom-style="Anexo"}'
FIGURE_MARKER = "FIG_"  # a marker that gives the number of one figure of its part
FIGURE_WORD = re.compile(r"\b(Figura|Figure) (\d+)\b")
BLANK_RUNS = re.compile(r"\n{3,}")
TOKEN = re.compile(r"\x01([^\x1f\x02]*)\x1f(\d+)\x02")


@dataclass(frozen=True)
class Part:
    module: str
    prefix: str
    sections: dict = field(default_factory=dict)  # marker in the document -> section file name
    quoted: bool = False  # only its values are quoted: the module keeps its own delivery and its open matters


@dataclass(frozen=True)
class Document:
    id: str
    title: str
    directory: Path
    parts: tuple
    delivery: dict = field(default_factory=dict)  # language -> (folder, name)
    open: dict = field(default_factory=dict)  # language -> open matters of the document itself (a method it lacks)
    requires: tuple = ()  # modules that must run for the document to be issued; empty: its first part
    kind: str = "memo"  # where it goes in the editable tree of a delivery project
    replaced_by: tuple = ()  # modules that, when they run, deliver in place of this document

    @property
    def modules(self):
        return tuple(part.module for part in self.parts)

    @property
    def owned(self):
        """The modules this document replaces: every part but those only quoted."""
        return tuple(part.module for part in self.parts if not part.quoted)

    @property
    def template(self):
        return self.directory / "template.es.md"

    def template_for(self, language):
        return self.directory / f"template.{language}.md"

    def section_for(self, name, language):
        return self.directory / "sections" / f"{name}.{language}.md"

    def absent(self, language):
        path = self.directory / f"absent.{language}.json"
        return read_json(path) if path.is_file() else {}


def load_document(path):
    data = read_json(path)
    for key in ("id", "title", "parts"):
        if key not in data:
            raise ManifestError(f"{path}: the document needs {key!r}")
    parts = tuple(Part(p["module"], p.get("prefix", ""), dict(p.get("sections", {})), bool(p.get("quoted", False))) for p in data["parts"])
    prefixes = [p.prefix for p in parts]
    if len(set(prefixes)) != len(prefixes):
        raise ManifestError(f"{data['id']}: two parts share a prefix")
    return Document(data["id"], data["title"], Path(path).parent, parts,
                    {k: tuple(v) for k, v in data.get("delivery", {}).items()},
                    {k: tuple(v) for k, v in data.get("open", {}).items()},
                    tuple(data.get("requires", (parts[0].module,))), data.get("kind", "memo"),
                    tuple(data.get("replaced_by", ())))


def discover(directory=BUILTIN_DOCUMENTS):
    return [load_document(path) for path in sorted(Path(directory).glob("*/document.json"))]


def owners(documents):
    """Module id -> the documents that replace it."""
    found = {}
    for document in documents:
        for module in document.owned:
            found.setdefault(module, []).append(document)
    return found


def issued(documents, ran):
    """The documents whose required parts ran and that no module replacing them ran; the other parts may be absent."""
    return [d for d in documents if set(d.requires) <= set(ran) and not set(d.replaced_by) & set(ran)]


def keep_markers(target, markers):
    write_json(target / MARKERS_FILE, {name: str(value) for name, value in markers.items()})


def _section(document, part, name, markers, language):
    path = document.section_for(name, language)
    if not path.is_file():
        raise TemplateError(f"{document.id}: section template not found: {path}")
    try:
        return templating.render(read_text(path), markers).strip("\n")
    except TemplateError as error:
        raise TemplateError(f"{document.id}, section {name} of {part.module}: {error}") from error


def markers(document, build, language):
    """Every marker of the document: the prefixed markers and the sections of each part, or their absent text."""
    absent, found = document.absent(language), {}
    for part in document.parts:
        path = build / part.module / MARKERS_FILE
        if path.is_file():
            own = _figure_tokens(part.prefix, read_json(path))
            found.update({part.prefix + name: value for name, value in own.items()})
            found.update({marker: _section(document, part, name, own, language)
                          for marker, name in part.sections.items()})
            continue
        found.update({name: _absent_text(entry, build)
                      for name, entry in absent.get("markers", {}).get(part.module, {}).items()})
        sections = absent.get("sections", {})
        missing = [marker for marker in part.sections if marker not in sections]
        if missing:
            raise TemplateError(f"{document.id}: no absent text for {', '.join(missing)} ({part.module} did not run)")
        found.update({marker: _absent_text(sections[marker], build) for marker in part.sections})
    return found


def _token(prefix, number):
    return f"\x01{prefix}\x1f{number}\x02"


def _figure_tokens(prefix, own):
    """The figure numbers of a part as tokens that ``renumber`` resolves with the final number of their caption.

    A part numbers its figures on its own; ``FIG_*`` markers give those numbers, and a text of the part that quotes
    "Figure N" with one of them quotes the same figure.
    """
    numbers = {str(value) for name, value in own.items() if name.startswith(FIGURE_MARKER) and str(value).isdigit()}
    if not numbers:
        return own
    quote = lambda m: f"{m.group(1)} {_token(prefix, m.group(2))}" if m.group(2) in numbers else m.group(0)
    return {name: _token(prefix, value) if name.startswith(FIGURE_MARKER) and str(value) in numbers
            else FIGURE_WORD.sub(quote, value) if isinstance(value, str) else value
            for name, value in own.items()}


def _absent_text(entry, build):
    """An absent text, or nothing when it names in ``unless`` a module that ran and covers the same matter."""
    if isinstance(entry, str):
        return entry
    ran = any((build / module / MARKERS_FILE).is_file() for module in entry.get("unless", ()))
    return "" if ran else entry["text"]


def _assets(folder):
    """The figures of a build: written output of a run, never assets read from the project."""
    return folder / "assets"


def _copy_figures(document, build, text, target):
    """The figures the document quotes, taken from the build of the part that drew them."""
    for name in sorted(set(ASSET.findall(text))):
        source = next((_assets(build / m) / name for m in document.modules
                       if (_assets(build / m) / name).is_file()), None)
        if source is not None:
            _assets(target).mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, _assets(target) / name)


def renumber(text):
    """Number the captions of the document in order: each part numbers its own figures from one. A figure token of
    a part takes the final number of its caption, in the caption and wherever the text quotes it."""
    counters, lines, caption, final = {}, [], False, {}
    for line in text.split("\n"):
        found = CAPTION.match(line) if caption else None
        if found:
            kind = found.group(1)
            counters[kind] = counters.get(kind, 0) + 1
            final[found.group(2)] = str(counters[kind])
            line = CAPTION.sub(f"{kind} {counters[kind]}.", line, count=1)
        caption = line.strip() == CAPTION_BLOCK
        lines.append(line)
    return TOKEN.sub(lambda m: final.get(m.group(0), m.group(2)), "\n".join(lines))


def render(document, build, language, mark):
    """Write the document in ``build/<document id>``; ``mark`` adds what the project states (invented data)."""
    target = build / document.id
    shutil.rmtree(target, ignore_errors=True)
    try:
        text = templating.render(read_text(document.template_for(language)), markers(document, build, language))
    except TemplateError as error:
        raise TemplateError(f"{document.id}: {error}") from error
    text = mark(BLANK_RUNS.sub("\n\n", renumber(text)))  # the clauses of an absent part leave runs of blank lines
    write_text(target / REPORT_FILE, text)
    _copy_figures(document, build, text, target)
    return target
