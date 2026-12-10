"""Documents: memos written from the markers of several modules (core/documents.py)."""
import json
import re
import tempfile
import unittest
from pathlib import Path

from pvharness.core import documents
from pvharness.core.errors import ManifestError, TemplateError
from pvharness.core.registry import Registry

MARKER = re.compile(r"@@([A-Z0-9_]+)@@")


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def sample(root, parts, template="# Title\n\n@@A_VALUE@@ @@A_TEXT@@\n", absent=None):
    folder = root / "doc"
    write(folder / "document.json", json.dumps({"id": "doc", "title": "Sample", "parts": parts}))
    for language in ("es", "en"):
        write(folder / f"template.{language}.md", template)
        write(folder / "sections" / f"text.{language}.md", "Value @@VALUE@@.")
        write(folder / f"absent.{language}.json", json.dumps(absent or {}))
    return documents.load_document(folder / "document.json")


class LoadTest(unittest.TestCase):
    def test_a_document_needs_parts_with_distinct_prefixes(self):
        with tempfile.TemporaryDirectory() as temp:
            with self.assertRaises(ManifestError):
                sample(Path(temp), [{"module": "a", "prefix": "A_"}, {"module": "b", "prefix": "A_"}])

    def test_a_quoted_part_is_not_owned_and_the_first_part_is_required(self):
        with tempfile.TemporaryDirectory() as temp:
            doc = sample(Path(temp), [{"module": "a", "prefix": "A_"}, {"module": "b", "prefix": "B_", "quoted": True}])
            self.assertEqual(doc.modules, ("a", "b"))
            self.assertEqual(doc.owned, ("a",))
            self.assertEqual(doc.requires, ("a",))
            self.assertEqual(documents.owners([doc]), {"a": [doc]})
            self.assertEqual(documents.issued([doc], ["a"]), [doc])
            self.assertEqual(documents.issued([doc], ["b"]), [])


class RenderTest(unittest.TestCase):
    def test_sections_and_prefixed_markers_come_from_the_part(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            doc = sample(root, [{"module": "a", "prefix": "A_", "sections": {"A_TEXT": "text"}}])
            documents.keep_markers(root / "build" / "a", {"VALUE": 7})
            target = documents.render(doc, root / "build", "es", lambda text: text)
            self.assertIn("7 Value 7.", (target / documents.REPORT_FILE).read_text(encoding="utf-8"))

    def test_a_part_that_did_not_run_takes_its_absent_text(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            absent = {"sections": {"A_TEXT": "Not evaluated."}, "markers": {"a": {"A_VALUE": "–"}}}
            doc = sample(root, [{"module": "a", "prefix": "A_", "sections": {"A_TEXT": "text"}}], absent=absent)
            (root / "build").mkdir()
            target = documents.render(doc, root / "build", "en", lambda text: text)
            self.assertIn("– Not evaluated.", (target / documents.REPORT_FILE).read_text(encoding="utf-8"))

    def test_a_missing_absent_text_is_an_error(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            doc = sample(root, [{"module": "a", "prefix": "A_", "sections": {"A_TEXT": "text"}}])
            with self.assertRaises(TemplateError):
                documents.markers(doc, root / "build", "es")

    def test_captions_are_numbered_in_order_across_parts(self):
        text = "\n".join(['::: {custom-style="Anexo"}', "Figura 1. a", ":::", '::: {custom-style="Anexo"}',
                          "Figura 1. b", ":::", "Figura 1. not a caption"])
        out = documents.renumber(text).split("\n")
        self.assertEqual((out[1], out[4], out[6]), ("Figura 1. a", "Figura 2. b", "Figura 1. not a caption"))

    def test_a_figure_reference_follows_its_caption_when_a_figure_comes_before(self):
        """CHG-222: a part numbers its figures from one; its references take the final caption numbers."""
        block = '::: {custom-style="Anexo"}'
        first = documents._figure_tokens("A_", {"FIG_X": "1"})
        second = documents._figure_tokens("B_", {"FIG_Y": "1", "NOTE": "as in Figura 1, and Figura 7 stays"})
        text = "\n".join([f"See Figura {first['FIG_X']}.", block, f"Figura {first['FIG_X']}. a", ":::",
                          f"See Figura {second['FIG_Y']}; {second['NOTE']}.", block, f"Figura {second['FIG_Y']}. b", ":::"])
        out = documents.renumber(text).split("\n")
        self.assertEqual(out[0], "See Figura 1.")
        self.assertEqual(out[4], "See Figura 2; as in Figura 2, and Figura 7 stays.")
        self.assertEqual((out[2], out[6]), ("Figura 1. a", "Figura 2. b"))


class BuiltinDocumentsTest(unittest.TestCase):
    def setUp(self):
        self.registry = Registry.discover()

    def test_the_four_memos_are_registered(self):
        self.assertEqual(sorted(d.id for d in self.registry.documents),
                         ["memo-01-solar", "memo-02-electrical", "memo-03-yield", "memo-04-structural"])

    def test_spanish_is_fv_mc_and_english_pv_cr(self):
        for document in self.registry.documents:
            with self.subTest(document=document.id):
                self.assertTrue(document.delivery["es"][1].startswith("FV-MC-0"))
                self.assertTrue(document.delivery["en"][1].startswith("PV-CR-0"))

    def test_both_languages_use_the_same_markers_and_every_section_exists(self):
        for document in self.registry.documents:
            found = {}
            for language in ("es", "en"):
                text = document.template_for(language).read_text(encoding="utf-8")
                found[language] = set(MARKER.findall(text))
                for part in document.parts:
                    for name in part.sections.values():
                        self.assertTrue(document.section_for(name, language).is_file(), (document.id, name))
                self.assertEqual(set(document.absent(language)), set(document.absent("es")))
            self.assertEqual(found["es"], found["en"], document.id)

    def test_both_languages_cite_the_same_memos_in_the_same_order(self):
        for document in self.registry.documents:
            for spanish in document.directory.rglob("*.es.*"):
                english = spanish.with_name(spanish.name.replace(".es.", ".en."))
                cited = re.findall(r"FV-MC-(\d\d)", spanish.read_text(encoding="utf-8"))
                self.assertEqual(cited, re.findall(r"PV-CR-(\d\d)", english.read_text(encoding="utf-8")), spanish)

    def test_a_document_with_an_unknown_module_is_refused(self):
        with tempfile.TemporaryDirectory() as temp:
            doc = sample(Path(temp), [{"module": "no-such-module", "prefix": "A_"}])
            with self.assertRaises(ManifestError):
                self.registry.add_documents([doc])

    def test_a_repeated_document_id_is_refused(self):
        with self.assertRaises(ManifestError):
            self.registry.add_documents([self.registry.documents[0]])


if __name__ == "__main__":
    unittest.main()
