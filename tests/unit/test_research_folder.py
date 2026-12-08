import tempfile
import unittest
from pathlib import Path

from pvharness.core.errors import KnowledgeError
from pvharness.knowledge.repository import KnowledgeBase, ResearchFolder, find, open_base, scoped
from tests.support import ROOT

SOURCES = ("https://example.org/a",)


def add(folder, question, theme="general", status="verified"):
    return folder.add("2026-01-01", "topic", question, "finding", status, SOURCES, theme)


class ResearchFolderTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.path = Path(self.temp.name)

    def tearDown(self):
        self.temp.cleanup()

    def test_each_theme_is_its_own_file_with_one_numbering(self):
        folder = ResearchFolder(self.path)
        self.assertEqual(add(folder, "first", "cables").id, "R-001")
        self.assertEqual(add(folder, "second", "wind").id, "R-002")
        self.assertEqual(sorted(p.name for p in self.path.glob("*.json")), ["cables.json", "wind.json"])
        again = ResearchFolder(self.path)
        self.assertEqual([e.id for e in again.entries], ["R-001", "R-002"])
        self.assertEqual(add(again, "third", "cables").id, "R-003")

    def test_a_question_answered_in_any_theme_is_not_researched_again(self):
        folder = ResearchFolder(self.path)
        add(folder, "How much?", "cables")
        self.assertFalse(folder.needs_research("how   much"))
        with self.assertRaises(KnowledgeError):
            add(folder, "How much?", "wind")

    def test_a_failed_search_is_replaced_in_its_own_theme(self):
        folder = ResearchFolder(self.path)
        failed = folder.add("2026-01-01", "t", "Q?", "nothing found", "not_found", (), "cables")
        found = add(folder, "Q?", "wind")
        self.assertEqual(found.id, failed.id)
        self.assertEqual(len(folder.entries), 1)
        self.assertFalse((self.path / "wind.json").exists())

    def test_search_covers_every_theme(self):
        folder = ResearchFolder(self.path)
        add(folder, "bifacial gain", "modules")
        add(folder, "cable ampacity", "cables")
        self.assertEqual([e.question for e in folder.search("ampacity")], ["cable ampacity"])

    def test_a_bad_theme_name_is_refused(self):
        with self.assertRaises(KnowledgeError):
            add(ResearchFolder(self.path), "q", "../outside")

    def test_open_base_chooses_by_path(self):
        self.assertIsInstance(open_base(self.path), ResearchFolder)
        self.assertIsInstance(open_base(self.path / "one.json"), KnowledgeBase)

    def test_the_repository_research_is_a_folder_with_unique_ids(self):
        folder = ResearchFolder(ROOT / "knowledge" / "research")
        ids = [e.id for e in folder.entries]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertGreaterEqual(len(ids), 46)
        self.assertFalse((ROOT / "knowledge" / "research.json").exists())


class StructuredSearchTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.research = ResearchFolder(self.root / "research")
        add(self.research, "bifacial gain", "modules")
        add(self.research, "cable ampacity", "cables", "secondary")
        self.research.add("2026-01-01", "t", "snow on bifacial", "nothing found", "not_found", (), "modules")
        experts = self.root / "experts"
        experts.mkdir()
        KnowledgeBase(experts / "works.json").add("2026-01-01", "t", "roof load", "finding", "verified", SOURCES)

    def tearDown(self):
        self.temp.cleanup()

    def pairs(self, scope):
        return scoped(scope, self.root / "research", self.root / "experts")

    def test_the_scope_chooses_what_is_searched(self):
        self.assertEqual(sorted({t for t, _ in find(self.pairs("research"))}), ["cables", "modules"])
        self.assertEqual({t for t, _ in find(self.pairs("experts"))}, {"works"})
        self.assertEqual(len(find(self.pairs("all"))), 4)

    def test_the_notes_of_an_expert_may_be_a_folder_of_themes(self):
        works = ResearchFolder(self.root / "experts" / "works")
        add(works, "roof access", "roofs")
        add(works, "annual cleaning", "maintenance")
        themes = {t for t, _ in find(self.pairs("experts"))}
        self.assertEqual(themes, {"works", "roofs", "maintenance"})
        self.assertEqual([e.question for _, e in find(self.pairs("experts"), theme="roofs")], ["roof access"])

    def test_status_and_theme_narrow_the_result(self):
        pairs = self.pairs("all")
        self.assertEqual([e.question for _, e in find(pairs, "bifacial", status="not_found")], ["snow on bifacial"])
        self.assertEqual([t for t, _ in find(pairs, "bifacial", theme="modules")], ["modules", "modules"])
        self.assertEqual(find(pairs, "bifacial", theme="cables"), [])

    def test_the_gaps_are_the_questions_not_found(self):
        self.assertEqual([(t, e.question) for t, e in find(self.pairs("all"), status="not_found")],
                         [("modules", "snow on bifacial")])


class EquivalentQuestionsTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.folder = ResearchFolder(Path(self.temp.name))
        self.folder.add("2026-01-01", "bifacial", "What is the typical bifacial gain?", "5 to 15 %", "secondary", SOURCES,
                        "modules", source_type="technical-article", concepts=("bifacial", "gain"), query="bifacial gain",
                        reviewed=3)

    def tearDown(self):
        self.temp.cleanup()

    def test_the_same_question_in_other_words_is_found_by_its_concepts(self):
        found = self.folder.similar("Expected energy increase from bifacial modules", ("bifacial", "gain"))
        self.assertEqual([e.id for e in found], ["R-001"])

    def test_without_concepts_the_content_words_decide(self):
        self.assertEqual(len(self.folder.similar("What is the typical bifacial gain for modules?")), 1)
        self.assertEqual(self.folder.similar("Cable ampacity at 60 C"), [])

    def test_a_concept_nobody_declared_finds_nothing(self):
        self.assertEqual(self.folder.similar("Another question", ("thermal",)), [])

    def test_the_optional_fields_are_stored_and_read_back(self):
        again = ResearchFolder(Path(self.temp.name)).entries[0]
        self.assertEqual((again.source_type, again.concepts, again.query, again.reviewed),
                         ("technical-article", ("bifacial", "gain"), "bifacial gain", 3))

    def test_an_entry_without_optional_fields_stores_none_of_them(self):
        self.folder.add("2026-01-01", "t", "Plain question", "finding", "verified", SOURCES, "modules")
        stored = (Path(self.temp.name) / "modules.json").read_text(encoding="utf-8")
        self.assertEqual(stored.count("source_type"), 1)

    def test_a_technical_article_cannot_be_verified(self):
        with self.assertRaises(KnowledgeError):
            self.folder.add("2026-01-01", "t", "Q2", "f", "verified", SOURCES, "modules", source_type="summary")

    def test_an_unknown_source_type_is_refused(self):
        with self.assertRaises(KnowledgeError):
            self.folder.add("2026-01-01", "t", "Q3", "f", "secondary", SOURCES, "modules", source_type="blog")


if __name__ == "__main__":
    unittest.main()
