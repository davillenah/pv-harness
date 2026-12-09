"""Repository over the research JSON files (one writer, atomic writes): one file, or one file per theme in a folder."""
import re
from dataclasses import asdict, dataclass
from pathlib import Path

from pvharness.core.errors import KnowledgeError
from pvharness.core.storage import read_json, write_json

STATUSES = ("verified", "secondary", "not_found")
# Kind of source of a result. A technical article or a summary can only support a ``secondary`` result.
SOURCE_TYPES = ("standard", "official-document", "original-publication", "journal", "manufacturer",
                "technical-article", "summary")
SECONDARY_ONLY = ("technical-article", "summary")
STOP_WORDS = frozenset("a an and are as at be by can for from how in is it its of on or than that the this to what "
                       "which with does do per".split())
SIMILARITY = 0.6  # share of content words two questions must have in common to be taken as the same question


def _normalize(text):
    return " ".join(re.findall(r"\w+", text.lower()))


def _rejection(record, error):
    """(question, reason) of a result that was not added, in words that do not leak the language's own errors."""
    if not isinstance(record, dict):
        return "?", "not a result: give an object with topic, question, finding and status"
    reason = f"missing field {error}" if isinstance(error, KeyError) else str(error)
    return record.get("question", "?"), reason


@dataclass(frozen=True)
class Entry:
    id: str
    date: str
    topic: str
    question: str
    finding: str
    status: str
    sources: tuple = ()
    source_type: str = ""  # optional: the kind of the main source
    concepts: tuple = ()  # optional: key concepts, to recognise the same question in other words
    query: str = ""  # optional: the search made
    reviewed: int = 0  # optional: how many sources were reviewed

    def __post_init__(self):
        if not all((self.id, self.topic, self.question, self.finding)):
            raise KnowledgeError("id, topic, question and finding are required")
        if not re.match(r"^\d{4}-\d{2}-\d{2}$", self.date):
            raise KnowledgeError(f"{self.id}: date must be YYYY-MM-DD")
        if self.status not in STATUSES:
            raise KnowledgeError(f"{self.id}: status must be one of {STATUSES}")
        if self.status != "not_found" and not self.sources:
            raise KnowledgeError(f"{self.id}: a finding needs at least one source")
        if self.source_type and self.source_type not in SOURCE_TYPES:
            raise KnowledgeError(f"{self.id}: source_type must be one of {SOURCE_TYPES}")
        if self.status == "verified" and self.source_type in SECONDARY_ONLY:
            raise KnowledgeError(f"{self.id}: a {self.source_type} supports only a secondary result")


def _entry(record):
    """An entry from its record; a file of notes may carry extra fields (a table header, rows) that are not an entry's."""
    known = {field: record[field] for field in Entry.__dataclass_fields__ if field in record}
    return Entry(**dict(known, sources=tuple(record.get("sources", ())), concepts=tuple(record.get("concepts", ()))))


OPTIONAL = ("source_type", "concepts", "query", "reviewed")


def content_words(text):
    """The words of a text that carry its meaning."""
    return {word for word in _normalize(text).split() if word not in STOP_WORDS}


def is_equivalent(entry, question, concepts=()):
    """True when the entry answers the same question: it declares every concept given, or shares most content words."""
    wanted = {_normalize(c) for c in concepts if c}
    known = {_normalize(c) for c in entry.concepts}
    if wanted and wanted <= known:
        return True
    words, other = content_words(question), content_words(entry.question)
    return bool(words and other) and len(words & other) / len(words | other) >= SIMILARITY


def _record(entry):
    """The entry as stored: the optional fields appear only when they hold something."""
    record = dict(asdict(entry), sources=list(entry.sources), concepts=list(entry.concepts))
    return {key: value for key, value in record.items() if key not in OPTIONAL or value}


class KnowledgeBase:
    def __init__(self, path):
        self.path = Path(path)
        data = read_json(path) if self.path.is_file() else {"entries": []}  # created on the first record
        self.description = data.get("description", "")
        self.entries = [_entry(e) for e in data["entries"]]

    def search(self, query):
        """Entries containing every word of the query."""
        words = _normalize(query).split()
        return [e for e in self.entries
                if all(w in _normalize(f"{e.topic} {e.question} {e.finding}") for w in words)]

    def find_question(self, question):
        wanted = _normalize(question)
        return next((e for e in self.entries if _normalize(e.question) == wanted), None)

    def similar(self, question, concepts=()):
        """Entries that answer the same question in other words (by concepts or by content words)."""
        return [e for e in self.entries if is_equivalent(e, question, concepts)]

    def needs_research(self, question):
        """True unless the question already has a verified or secondary answer."""
        entry = self.find_question(question)
        return entry is None or entry.status == "not_found"

    def add_many(self, date, records, others=()):
        """Add research results. Returns the added entries and the (question, reason) of every rejected one."""
        added, rejected = [], []
        for record in records:
            try:
                for other in others:
                    if not other.needs_research(record["question"]):
                        raise KnowledgeError(f"question already answered in {other.path}")
                added.append(self.add(date, record["topic"], record["question"], record["finding"],
                                      record["status"], record.get("sources", ()),
                                      **{key: record[key] for key in OPTIONAL if key in record}))
            except (KnowledgeError, KeyError, TypeError) as error:
                rejected.append(_rejection(record, error))
        return added, rejected

    def next_id(self):
        numbers = [int(e.id.split("-")[1]) for e in self.entries]
        return f"R-{max(numbers, default=0) + 1:03d}"

    def add(self, date, topic, question, finding, status, sources=(), entry_id=None, **optional):
        existing = self.find_question(question)
        if existing and existing.status != "not_found":
            raise KnowledgeError(f"question already answered in {existing.id}")
        entry = Entry(existing.id if existing else entry_id or self.next_id(), date, topic, question, finding, status,
                      tuple(sources), **optional)
        if existing:
            self.entries[self.entries.index(existing)] = entry
        else:
            self.entries.append(entry)
        self.save()
        return entry

    def save(self):
        write_json(self.path, {"description": self.description, "entries": [_record(e) for e in self.entries]})


THEME = re.compile(r"^[a-z][a-z0-9-]*$")
DEFAULT_THEME = "general"


class ResearchFolder:
    """The research of a folder: one file per theme, one numbering (``R-001``...) across all of them.

    It answers like a single base: a question answered in any theme is answered, and a new result goes to the theme
    it is given (``general`` when none).
    """

    def __init__(self, folder):
        self.path = Path(folder)
        self.bases = {file.stem: KnowledgeBase(file) for file in sorted(self.path.glob("*.json"))}

    @property
    def entries(self):
        return sorted((e for base in self.bases.values() for e in base.entries), key=lambda e: e.id)

    def search(self, query):
        return [e for base in self.bases.values() for e in base.search(query)]

    def find_question(self, question):
        return next((found for base in self.bases.values() if (found := base.find_question(question))), None)

    def needs_research(self, question):
        entry = self.find_question(question)
        return entry is None or entry.status == "not_found"

    def next_id(self):
        numbers = [int(e.id.split("-")[1]) for e in self.entries]
        return f"R-{max(numbers, default=0) + 1:03d}"

    def similar(self, question, concepts=()):
        return [e for base in self.bases.values() for e in base.similar(question, concepts)]

    def add(self, date, topic, question, finding, status, sources=(), theme=DEFAULT_THEME, **optional):
        if not THEME.match(theme):
            raise KnowledgeError(f"theme {theme!r}: use lowercase words joined by hyphens")
        existing = self.find_question(question)
        if existing and existing.status != "not_found":
            raise KnowledgeError(f"question already answered in {existing.id}")
        holder = next((b for b in self.bases.values() if existing in b.entries), None) if existing else None
        base = holder or self.bases.setdefault(theme, KnowledgeBase(self.path / f"{theme}.json"))
        return base.add(date, topic, question, finding, status, sources, entry_id=self.next_id(), **optional)

    def add_many(self, date, records, others=()):
        added, rejected = [], []
        for record in records:
            try:
                for other in others:
                    if not other.needs_research(record["question"]):
                        raise KnowledgeError(f"question already answered in {other.path}")
                added.append(self.add(date, record["topic"], record["question"], record["finding"],
                                      record["status"], record.get("sources", ()), record.get("theme", DEFAULT_THEME),
                                      **{key: record[key] for key in OPTIONAL if key in record}))
            except (KnowledgeError, KeyError, TypeError) as error:
                rejected.append(_rejection(record, error))
        return added, rejected


def open_base(path):
    """The base at a path: a folder of themes, or one file."""
    return ResearchFolder(path) if Path(path).is_dir() else KnowledgeBase(path)


SCOPES = ("research", "experts", "all")


def themes_of(base):
    """The files of a base with their theme (the file name): a folder has one per theme, a file is its own."""
    if isinstance(base, ResearchFolder):
        return list(base.bases.items())
    return [(Path(base.path).stem, base)]


def scoped(scope, research, experts_directory):
    """(theme, base) of the research, of the experts' notes, or of both."""
    found = themes_of(open_base(research)) if scope in ("research", "all") else []
    if scope in ("experts", "all"):
        for path in expert_notes(experts_directory):
            found += themes_of(open_base(path))
    return found


def expert_notes(experts_directory):
    """The notes of the experts: a file, or a folder with one file per theme."""
    return sorted(p for p in Path(experts_directory).glob("*") if p.is_dir() or p.suffix == ".json")


def find(pairs, query="", status=None, theme=None):
    """(theme, entry) of the entries that contain every word of the query, of that status and theme."""
    return [(label, entry) for label, base in pairs if theme in (None, label)
            for entry in (base.search(query) if query else base.entries) if status in (None, entry.status)]
