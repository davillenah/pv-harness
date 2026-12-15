"""Editable tree of a delivery project: each document in its own folder, ready for the word processor.

A project that declares ``editables`` in its project file receives, on every run, its memos, its specification and
its lists in the editable tree of the job (``02_Editables`` in Spanish), with the layout an issue expects:

    <root>/<category>/<folder>/<name>.md     the document
    <root>/<category>/<folder>/assets/       its figures
    <root>/<category>/<folder>/00_config/    cover metadata, index and the Word template of the client
    <root>/<category>/<folder>/.ztr-directory  the project file of the Markdown editor (file order and title)

The specification and the lists go straight into their category folder. Folder names follow the language
(``editables.<language>.json``). Cover metadata, Word templates and document titles are project data, declared in the
project file; nothing here names a client.

A file the user edited after the harness wrote it is never overwritten: the harness keeps the hash of what it wrote
in ``.pvharness/published/editables.json`` and rewrites a file only when it still holds that content. The document
itself is a result of the pipeline and is always rewritten (rule 23).
"""
import hashlib
import json
import re
import shutil
import zipfile
from dataclasses import dataclass, field, replace
from pathlib import Path, PurePosixPath

from pvharness.core.documents import CAPTION_BLOCK
from pvharness.core import spelled
from pvharness.core.errors import ProjectError
from pvharness.core.hidden import INTERNAL
from pvharness.core.storage import read_json

LAYOUTS = Path(__file__).parent / "delivery"
KINDS = ("memo", "specification", "lists")
LEDGER = Path(INTERNAL) / "published" / "editables.json"
NUMBERED_HEADING = re.compile(r"^(#{1,6})\s+(?:\d+(?:\.\d+)*\.?)\s+(?=\S)", re.MULTILINE)
META_KEYS = ("company", "manager", "author", "subject", "status")


@dataclass(frozen=True)
class Settings:
    """What the project file declares under ``editables``."""
    root: Path
    metadata: dict = field(default_factory=dict)  # company, manager, author, subject, status of every cover
    word_templates: dict = field(default_factory=dict)  # document id or "default" -> .docx of the client
    titles: dict = field(default_factory=dict)  # document id -> title of the issued file (default: name in capitals)
    documents: dict = field(default_factory=dict)  # document id -> cover fields of that document (category, ...)
    caption_style: str = "caption"  # paragraph style of the figure captions in the Word template
    chapters: tuple = ()  # chapter files of the client's tender template, in order (see ``Chapter``)
    counts_in_words: bool = True  # `dos (2) inversores` in the running text, as a signed delivery writes (CHG-244)

    @classmethod
    def parse(cls, raw, directory):
        if raw in (None, {}):
            return None
        if not isinstance(raw, dict) or not isinstance(raw.get("root"), str) or not raw["root"].strip():
            raise ProjectError("project.editables: give an object with 'root', the editable folder of the job")
        if not isinstance(raw.get("counts_in_words", True), bool):
            raise ProjectError("project.editables.counts_in_words: true or false")
        if not isinstance(raw.get("caption_style", "caption"), str):
            raise ProjectError("project.editables.caption_style: give the name of a paragraph style")
        for key in ("metadata", "word_templates", "titles", "documents", "specification"):
            if not isinstance(raw.get(key, {}), dict):
                raise ProjectError(f"project.editables.{key}: give an object")
        unknown = set(raw.get("metadata", {})) - set(META_KEYS)
        if unknown:
            raise ProjectError(f"project.editables.metadata: unknown keys {', '.join(sorted(unknown))}; use {', '.join(META_KEYS)}")
        directory = Path(directory)
        templates = {key: (directory / value).resolve() for key, value in raw.get("word_templates", {}).items()}
        return cls((directory / raw["root"]).resolve(), dict(raw.get("metadata", {})), templates,
                   dict(raw.get("titles", {})), dict(raw.get("documents", {})), raw.get("caption_style", "caption"),
                   Chapter.parse_all(raw.get("specification", {}).get("chapters", [])), raw.get("counts_in_words", True))


@dataclass(frozen=True)
class Chapter:
    """One file of the specification in the client's tender template.

    ``sections``: top-level headings of the specification written into this file, in order; ``level``: the heading
    level the first of them takes (the others keep their relative depth); ``title``: wording that replaces the first
    heading, or the heading of a chapter that carries no section. A chapter with neither is the client's or the
    user's (fixed clauses, responsibles): it is listed in the export and never written, except an empty placeholder
    when it is missing."""
    file: str
    sections: tuple = ()
    level: int = 1
    title: str = ""

    @property
    def written(self):
        return bool(self.sections or self.title)

    @classmethod
    def parse_all(cls, raw):
        label = "project.editables.specification.chapters"
        if not isinstance(raw, list):
            raise ProjectError(f"{label}: give a list of chapter files")
        found, files = [], set()
        for index, item in enumerate(raw):
            if not isinstance(item, dict) or not isinstance(item.get("file"), str) or not item["file"].endswith(".md"):
                raise ProjectError(f"{label}[{index}]: give 'file', a Markdown file relative to the specification folder")
            if item["file"] in files or Path(item["file"]).is_absolute() or ".." in Path(item["file"]).parts:
                raise ProjectError(f"{label}[{index}]: {item['file']!r} is repeated or leaves the specification folder")
            files.add(item["file"])
            sections, level = item.get("sections", []), item.get("level", 1)
            if not isinstance(sections, list) or not all(isinstance(s, str) and s.strip() for s in sections):
                raise ProjectError(f"{label}[{index}].sections: give a list of headings of the specification")
            if isinstance(level, bool) or level not in range(1, 7):
                raise ProjectError(f"{label}[{index}].level: give a heading level from 1 to 6")
            if not isinstance(item.get("title", ""), str):
                raise ProjectError(f"{label}[{index}].title: give a text")
            found.append(cls(item["file"], tuple(sections), level, item.get("title", "")))
        return tuple(found)


def layout(language):
    path = LAYOUTS / f"editables.{language}.json"
    if not path.is_file():
        raise ProjectError(f"no editable layout for language {language!r}")
    return read_json(path)


def editable_folder(language):
    """The editable tree inside a job folder, as the layout of ``language`` names it (the parent of the memo folder)."""
    words = layout(language)
    for relative in words["tree"]:
        path = PurePosixPath(relative)
        if path.name == words["folders"]["memo"] and len(path.parts) > 1:
            return path.parent.as_posix()
    raise ProjectError(f"the layout of {language!r} names no editable tree")


def for_job(settings, job, language):
    """``settings`` with the editable tree of a job folder given by whoever calls the harness (the coordinator).

    The harness does not keep where the job lives: the caller says it on every call (``--job``). A project that
    declares no ``editables`` gets the default settings; one that does keeps its covers, templates and chapters."""
    job = Path(job)
    if not job.is_dir():
        raise ProjectError(f"{job}: the job folder does not exist; create it first ('layout')")
    root = (job / editable_folder(language)).resolve()
    return Settings(root) if settings is None else replace(settings, root=root)


def numbers_headings(template):
    """True when the Word template numbers its headings by itself: the Markdown then carries no numbers."""
    if not template or not Path(template).is_file():
        return False
    with zipfile.ZipFile(template) as archive:
        styles = archive.read("word/styles.xml").decode("utf-8", "replace")
    style = re.search(r'<w:style [^>]*w:styleId="Heading1".*?</w:style>', styles, re.S)
    return bool(style and "<w:numPr>" in style.group(0))


def strip_heading_numbers(text):
    """``# 2. Normativa`` -> ``# Normativa``; annex letters and unnumbered headings are kept."""
    return NUMBERED_HEADING.sub(lambda m: m.group(1) + " ", text)


FIGURE_WITH_CAPTION = re.compile(r"!\[[^\]]*\](\([^)\s]+\)(?:\{[^}]*\})?)(\s*\n\s*\n)" + re.escape(CAPTION_BLOCK))


def captions(text, style):
    """A figure followed by its caption block loses its alternative text (the word processor would print it as a
    second caption) and the block takes the caption style of the client's template."""
    text = FIGURE_WITH_CAPTION.sub(lambda m: "![]" + m.group(1) + m.group(2) + CAPTION_BLOCK, text)
    return text.replace(CAPTION_BLOCK, '::: {custom-style="%s"}' % style)


TOP_HEADING = re.compile(r"^# (.+?)\s*$", re.MULTILINE)
HEADING = re.compile(r"^(#{1,6})(?=\s)", re.MULTILINE)


def split_sections(text):
    """``(preamble, {heading: block})`` of the top-level sections of a document; a block starts at its heading."""
    starts = list(TOP_HEADING.finditer(text))
    if not starts:
        return text, {}
    blocks = {}
    for current, following in zip(starts, starts[1:] + [None]):
        heading = current.group(1)
        if heading in blocks:
            raise ProjectError(f"the specification repeats the heading {heading!r}: chapters cannot be told apart")
        blocks[heading] = text[current.start():following.start() if following else len(text)].strip() + "\n"
    return text[:starts[0].start()].strip(), blocks


def shift_headings(text, levels):
    """Move every heading ``levels`` deeper (never beyond level 6)."""
    return HEADING.sub(lambda m: "#" * min(6, len(m.group(1)) + levels), text) if levels else text


def retitle(text, title):
    """Replace the wording of the first heading."""
    return re.sub(r"^(#{1,6}) .*$", lambda m: f"{m.group(1)} {title}", text, count=1, flags=re.MULTILINE)


def chapter_texts(text, chapters):
    """Text of every chapter written by the harness: ``{file: text}``. Every top-level section of the
    specification goes to exactly one chapter, so that nothing of the pipeline is lost or repeated."""
    preamble, blocks = split_sections(text)
    claimed = [heading for chapter in chapters for heading in chapter.sections]
    unknown = sorted(set(claimed) - set(blocks))
    if unknown:
        raise ProjectError("project.editables.specification.chapters: the specification has no section "
                           + ", ".join(repr(h) for h in unknown) + "; its sections are " + ", ".join(repr(h) for h in blocks))
    repeated = sorted({h for h in claimed if claimed.count(h) > 1})
    left = [h for h in blocks if h not in claimed]
    if repeated or left:
        raise ProjectError("project.editables.specification.chapters: give every section of the specification to one "
                           "chapter; " + "; ".join(filter(None, [
                               repeated and "repeated: " + ", ".join(map(repr, repeated)),
                               left and "not placed: " + ", ".join(map(repr, left))])))
    texts, pending = {}, preamble
    for chapter in chapters:
        if not chapter.written:
            continue
        if chapter.sections:
            body = "\n".join(shift_headings(blocks[h], chapter.level - 1) for h in chapter.sections)
            body = retitle(body, chapter.title) if chapter.title else body
        else:
            body = "#" * chapter.level + " " + chapter.title + "\n"
        if pending:  # the preamble (a notice of the data) opens the first chapter of the harness
            body, pending = pending + "\n\n" + body, ""
        texts[chapter.file] = body
    return texts


def title_of(settings, document_id, name):
    return settings.titles.get(document_id) or name.upper()


COVER_KEYS = ("category", "title", "description", "keywords")


def cover_defaults(folder, language):
    """Translated cover wording of a document (``cover.<language>.json`` beside its template), or nothing."""
    path = Path(folder) / f"cover.{language}.json" if folder else None
    if not path or not path.is_file():
        return {}
    data = read_json(path)
    unknown = set(data) - set(COVER_KEYS)
    if unknown:
        raise ProjectError(f"{path}: unknown keys {', '.join(sorted(unknown))}; use {', '.join(COVER_KEYS)}")
    return data


def cover(settings, document_id, name, kind, words, defaults=None):
    """YAML front matter of the cover file: the declared metadata, then the wording of the document in the language
    of the run, then what the project declares for that document; a value not declared is left out. Without any
    title the cover reads the file name, ``FV-MC-01 Recurso Solar ...``."""
    fields = {**settings.metadata, "category": words["categories"][kind], **(defaults or {}),
              **settings.documents.get(document_id, {})}
    fields.setdefault("title", name.replace("_", " "))
    lines = ["---"]
    for key, value in fields.items():
        if isinstance(value, list):
            lines.append(f"{key}: [{', '.join(str(v) for v in value)}]")
        else:
            lines.append(f"{key}: {json.dumps(str(value), ensure_ascii=False)}")
    lines.append("---")
    return "\n".join(lines) + "\n"


def editor_project(title, files):
    """The project file of the Markdown editor: the files exported, in order, and the title of the export."""
    return json.dumps({"sorting": "name-up", "project": {"title": title, "profiles": ["Microsoft Word.yaml"],
                       "files": list(files), "cslStyle": "", "templates": {"tex": "", "html": ""}},
                       "icon": None, "color": None}, ensure_ascii=False)


class Ledger:
    """Hashes of the files the harness wrote in the editable tree."""

    def __init__(self, project_directory):
        self.path = Path(project_directory) / LEDGER
        self.hashes = read_json(self.path) if self.path.is_file() else {}

    @staticmethod
    def _hash(data):
        return hashlib.sha256(data).hexdigest()

    def writable(self, path):
        """A file may be written when it does not exist or still holds what the harness wrote."""
        path = Path(path)
        if not path.is_file():
            return True
        return self.hashes.get(str(path)) == self._hash(path.read_bytes())

    def write(self, path, data):
        path = Path(path)
        if not self.writable(path):
            return False
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        self.hashes[str(path)] = self._hash(data)
        return True

    def save(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(json.dumps(self.hashes, indent=1, sort_keys=True), encoding="utf-8")


def target_folder(settings, words, kind, folder):
    category = settings.root / words["folders"][kind]
    return category / folder if kind == "memo" else category


def write(project, settings, build_directory, document_id, kind, delivery, language, source=None):
    """Write one document of the pipeline in the editable tree; returns the paths written. ``source``: the folder
    of the document or module, where its translated cover wording lives."""
    if kind not in KINDS:
        raise ProjectError(f"{document_id}: unknown kind of document {kind!r}; use {', '.join(KINDS)}")
    words = layout(language)
    folder, name = delivery
    destination = target_folder(settings, words, kind, folder)
    destination.mkdir(parents=True, exist_ok=True)
    template = settings.word_templates.get(document_id) or settings.word_templates.get("default")
    if template and not Path(template).is_file():
        raise ProjectError(f"project.editables.word_templates: {template} does not exist")
    ledger = Ledger(project.directory)
    text = (Path(build_directory) / "report.md").read_text(encoding="utf-8")
    if numbers_headings(template):
        text = strip_heading_numbers(text)
    text = captions(text, settings.caption_style)
    if settings.counts_in_words:
        text = spelled.counts_in_words(text, language, words.get("counted_nouns", {}))
    if kind == "specification" and settings.chapters:
        written, bodies = write_chapters(destination, text, settings.chapters, ledger), [c.file for c in settings.chapters]
    else:
        report = destination / f"{name}.md"
        report.write_text(text, encoding="utf-8")
        written, bodies = [report], [report.name]
    assets = Path(build_directory) / "assets"
    if assets.is_dir() and any(assets.iterdir()):
        shutil.copytree(assets, destination / "assets", dirs_exist_ok=True)
    config = destination / words["config"]
    title = title_of(settings, document_id, name)
    defaults = cover_defaults(source, language)
    ledger.write(config / words["cover"], cover(settings, document_id, name, kind, words, defaults).encode("utf-8"))
    ledger.write(config / words["index"], b"---\ntoc: true\n---\n")
    if template:
        copy = config / words["template"]
        if not copy.is_file():  # the client's template is copied once; the user may adjust the copy
            shutil.copyfile(template, copy)
    files = [f"{words['config']}/{words['cover']}", f"{words['config']}/{words['index']}", *bodies]
    if ledger.write(destination / ".ztr-directory", editor_project(title, files).encode("utf-8")):
        written.append(destination / ".ztr-directory")
    ledger.save()
    return written


def write_chapters(destination, text, chapters, ledger):
    """The chapters of the harness are results and always rewritten; a chapter of the client or the user that is
    missing gets an empty placeholder, which the user replaces and the harness never touches again."""
    texts = chapter_texts(text, chapters)
    written = []
    for chapter in chapters:
        path = destination / chapter.file
        if chapter.file in texts:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(texts[chapter.file], encoding="utf-8")
            written.append(path)
        elif not path.exists() and ledger.write(path, b""):
            written.append(path)
    return written


def scaffold(root, language):
    """Create the folder tree of a delivery project (never overwrites a file). Returns the folders created."""
    words = layout(language)
    root = Path(root)
    created = []
    for relative in words["tree"]:
        path = root / relative
        if not path.is_dir():
            path.mkdir(parents=True)
            created.append(path)
    for name, text in words["root_files"].items():
        path = root / name
        if not path.exists():
            path.write_text("\n".join(text) + "\n", encoding="utf-8")
            created.append(path)
    return created
