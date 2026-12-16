"""Editable tree of a delivery project and issue of a revision."""
import datetime
import json
import shutil
import tempfile
import unittest
import zipfile
from pathlib import Path

from pvharness.core import editables
from pvharness.core.errors import ProjectError
from pvharness.core.project import Project
from pvharness.core.publishing import publish

STYLES = ('<w:styles xmlns:w="w"><w:style w:type="paragraph" w:styleId="Heading1"><w:pPr>{}</w:pPr></w:style>'
          '</w:styles>')


def word_template(path, numbered):
    with zipfile.ZipFile(path, "w") as archive:
        archive.writestr("word/styles.xml", STYLES.format('<w:numPr><w:numId w:val="1"/></w:numPr>' if numbered else ""))
    return path


def project_with_editables(root, **extra):
    hidden = root / "pv" / ".pvharness"
    hidden.mkdir(parents=True)
    data = {"id": "p", "discipline": "photovoltaic", "modules": [], "editables": {"root": "../02_Editables", **extra}}
    (hidden / "project.json").write_text(json.dumps(data), encoding="utf-8")
    return Project.load(root / "pv")


def build(root, text):
    folder = root / "build"
    (folder / "assets").mkdir(parents=True, exist_ok=True)
    (folder / "report.md").write_text(text, encoding="utf-8")
    (folder / "assets" / "f.png").write_bytes(b"png")
    return folder


REPORT = ("# 1. Objeto\n\n## 1.1 Alcance\n\n# Anexo A. Datos\n\n![Texto](./assets/f.png){ width=80% }\n\n"
          '::: {custom-style="Anexo"}\nFigura 1. Texto.\n:::\n')


class SettingsTest(unittest.TestCase):
    def test_no_declaration_means_no_editable_tree(self):
        self.assertIsNone(editables.Settings.parse(None, "."))

    def test_root_and_metadata_keys_are_checked(self):
        with self.assertRaisesRegex(ProjectError, "root"):
            editables.Settings.parse({"metadata": {}}, ".")
        with self.assertRaisesRegex(ProjectError, "unknown keys"):
            editables.Settings.parse({"root": "x", "metadata": {"client": "y"}}, ".")


class TextTest(unittest.TestCase):
    def test_heading_numbers_are_removed_and_annex_letters_kept(self):
        self.assertEqual(editables.strip_heading_numbers("# 2. Normativa\n## 2.1 Datos\n# Anexo A. X"),
                         "# Normativa\n## Datos\n# Anexo A. X")

    def test_a_figure_with_its_caption_block_loses_its_alternative_text(self):
        text = editables.captions(REPORT, "caption")
        self.assertIn("![](./assets/f.png){ width=80% }", text)
        self.assertIn('::: {custom-style="caption"}', text)
        self.assertNotIn("Anexo\"}", text)

    def test_links_of_a_chapter_in_a_subfolder_are_made_relative_to_the_document(self):
        from pvharness.issuing.word import rebase
        self.assertEqual(rebase("![a](./assets/x.png) [l](https://x) [c](#s)", "No_Editar"),
                         "![a](No_Editar/assets/x.png) [l](https://x) [c](#s)")
        self.assertEqual(rebase("![a](./assets/x.png)", "."), "![a](./assets/x.png)")
        self.assertEqual(rebase("![a](./No_Editar/assets/x.png)", "No_Editar"), "![a](No_Editar/assets/x.png)")

    def test_the_template_tells_whether_headings_are_numbered(self):
        with tempfile.TemporaryDirectory() as temp:
            self.assertTrue(editables.numbers_headings(word_template(Path(temp) / "a.docx", True)))
            self.assertFalse(editables.numbers_headings(word_template(Path(temp) / "b.docx", False)))
            self.assertFalse(editables.numbers_headings(None))


class WriteTest(unittest.TestCase):
    def test_a_memo_gets_its_folder_cover_index_template_and_editor_project(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp).resolve()
            word_template(root / "plantilla.docx", True)
            project = project_with_editables(root, metadata={"company": "Empresa"},
                                             word_templates={"default": "../plantilla.docx"})
            written = publish(project, "memo-01", build(root, REPORT), root / "t.md", "es",
                              ("01_Recurso_Solar", "FV-MC-01_Recurso_Solar"), "memo")
            folder = root / "02_Editables" / "01_Calculos_y_Memorias" / "01_Recurso_Solar"
            self.assertEqual(written[0], folder / "FV-MC-01_Recurso_Solar.md")
            self.assertTrue(written[0].read_text(encoding="utf-8").startswith("# Objeto\n\n## Alcance"))
            self.assertTrue((folder / "assets" / "f.png").is_file())
            self.assertTrue((folder / "00_config" / "plantilla.docx").is_file())
            cover = (folder / "00_config" / "00_01_portada.md").read_text(encoding="utf-8")
            self.assertIn('company: "Empresa"', cover)
            self.assertIn('category: "Memoria de Cálculo"', cover)
            editor = json.loads((folder / ".ztr-directory").read_text(encoding="utf-8"))["project"]
            self.assertEqual(editor["title"], "FV-MC-01_RECURSO_SOLAR")
            self.assertEqual(editor["files"][-1], "FV-MC-01_Recurso_Solar.md")

    def test_a_cover_edited_by_the_user_is_kept(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp).resolve()
            project = project_with_editables(root)
            delivery = ("01_A", "FV-MC-01_A")
            publish(project, "m", build(root, REPORT), root / "t.md", "es", delivery, "memo")
            cover = root / "02_Editables" / "01_Calculos_y_Memorias" / "01_A" / "00_config" / "00_01_portada.md"
            cover.write_text("---\ntitle: mine\n---\n", encoding="utf-8")
            publish(project, "m", build(root, "# 1. Otro\n"), root / "t.md", "es", delivery, "memo")
            self.assertEqual(cover.read_text(encoding="utf-8"), "---\ntitle: mine\n---\n")
            self.assertIn("# 1. Otro", (cover.parents[1] / "FV-MC-01_A.md").read_text(encoding="utf-8"))

    def test_specification_and_lists_go_into_their_category_folder(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp).resolve()
            project = project_with_editables(root)
            spec = publish(project, "s", build(root, "# P\n"), root / "t.md", "es", ("14_X", "FV-PET-01_X"), "specification")
            self.assertEqual(spec[0].parent, root / "02_Editables" / "03_Pliego")
            lists = publish(project, "l", build(root, "# L\n"), root / "t.md", "en", ("13_X", "PV-BOM-01_X"), "lists")
            self.assertEqual(lists[0].parent, root / "02_Editables" / "04_Quantities_and_Quotation")

    def test_the_specification_is_split_into_the_chapters_of_the_client_template(self):
        chapters = [{"file": "No_Editar/01_01_Introduccion.md"},
                    {"file": "04_01_ETP.md", "title": "Especificaciones Técnicas Particulares"},
                    {"file": "04_06_Marco_Normativo.md", "sections": ["Normas aplicables"], "level": 2,
                     "title": "Marco normativo"},
                    {"file": "04_09_Ensayos.md", "sections": ["Ensayos", "Recepción"], "level": 2}]
        spec = ("> aviso\n\n# Normas aplicables\n\n- IEC\n\n# Ensayos\n\n## Campo\n\nTexto.\n\n# Recepción\n\nFin.\n")
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp).resolve()
            project = project_with_editables(root, specification={"chapters": chapters})
            client = root / "02_Editables" / "03_Pliego" / "No_Editar" / "01_01_Introduccion.md"
            client.parent.mkdir(parents=True)
            client.write_text("# Introducción\n\nDel cliente.\n", encoding="utf-8")
            publish(project, "technical-specification", build(root, spec), root / "t.md", "es",
                    ("14_X", "FV-PET-01_X"), "specification")
            folder = client.parents[1]
            self.assertFalse((folder / "FV-PET-01_X.md").exists())
            self.assertEqual(client.read_text(encoding="utf-8"), "# Introducción\n\nDel cliente.\n")
            self.assertEqual((folder / "04_01_ETP.md").read_text(encoding="utf-8"),
                             "> aviso\n\n# Especificaciones Técnicas Particulares\n")
            self.assertEqual((folder / "04_06_Marco_Normativo.md").read_text(encoding="utf-8"), "## Marco normativo\n\n- IEC\n")
            tests = (folder / "04_09_Ensayos.md").read_text(encoding="utf-8")
            self.assertIn("## Ensayos\n\n### Campo", tests)
            self.assertIn("## Recepción", tests)
            files = json.loads((folder / ".ztr-directory").read_text(encoding="utf-8"))["project"]["files"]
            self.assertEqual(files[2:], [c["file"] for c in chapters])

    def test_every_section_of_the_specification_goes_to_one_chapter(self):
        chapters = editables.Chapter.parse_all([{"file": "a.md", "sections": ["Objeto"]}])
        with self.assertRaisesRegex(ProjectError, "not placed: 'Alcance'"):
            editables.chapter_texts("# Objeto\n\nx\n\n# Alcance\n\ny\n", chapters)
        with self.assertRaisesRegex(ProjectError, "no section 'Otro'"):
            editables.chapter_texts("# Objeto\n", editables.Chapter.parse_all([{"file": "a.md", "sections": ["Otro"]}]))
        with self.assertRaisesRegex(ProjectError, "leaves the specification folder"):
            editables.Chapter.parse_all([{"file": "../a.md"}])

    def test_a_missing_client_chapter_gets_a_placeholder_that_is_never_rewritten(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp).resolve()
            project = project_with_editables(root, specification={"chapters": [
                {"file": "01_Responsables.md"}, {"file": "02_P.md", "sections": ["P"]}]})
            publish(project, "s", build(root, "# P\n"), root / "t.md", "es", ("14_X", "FV-PET-01_X"), "specification")
            mine = root / "02_Editables" / "03_Pliego" / "01_Responsables.md"
            self.assertEqual(mine.read_text(encoding="utf-8"), "")
            mine.write_text("# Responsables\n", encoding="utf-8")
            publish(project, "s", build(root, "# P\n"), root / "t.md", "es", ("14_X", "FV-PET-01_X"), "specification")
            self.assertEqual(mine.read_text(encoding="utf-8"), "# Responsables\n")

    def test_the_cover_takes_the_wording_of_the_document_unless_the_project_declares_its_own(self):
        source = Path(editables.__file__).parents[1] / "documents" / "memo_01_solar"
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp).resolve()
            project = project_with_editables(root, documents={"memo-01-solar": {"description": "Propia."}})
            editables.write(project, project.editables, build(root, REPORT), "memo-01-solar", "memo",
                            ("01_A", "FV-MC-01_A"), "es", source)
            cover = (root / "02_Editables" / "01_Calculos_y_Memorias" / "01_A" / "00_config" / "00_01_portada.md"
                     ).read_text(encoding="utf-8")
            self.assertIn('title: "FV-MC-01: Recurso Solar, Climatología y Geometría Solar"', cover)
            self.assertIn('category: "Memoria de Cálculo - FV-MC-01"', cover)
            self.assertIn('description: "Propia."', cover)
            self.assertIn("keywords: [FV-MC-01, Recurso solar", cover)

    def test_every_editable_document_has_its_cover_wording_in_both_languages(self):
        package = Path(editables.__file__).parents[1]
        folders = [p.parent for p in package.glob("documents/*/document.json")]
        folders += [p.parent for p in package.glob("modules/*/manifest.json")
                    if json.loads(p.read_text(encoding="utf-8")).get("kind") in ("specification", "lists")]
        self.assertEqual(len(folders), 12)
        for folder in folders:
            with self.subTest(folder=folder.name):
                es, en = (editables.cover_defaults(folder, language) for language in ("es", "en"))
                self.assertEqual(set(es), set(editables.COVER_KEYS))
                self.assertEqual(set(es), set(en))
                self.assertEqual(len(es["keywords"]), len(en["keywords"]))

    def test_a_missing_word_template_is_refused(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp).resolve()
            project = project_with_editables(root, word_templates={"default": "absent.docx"})
            with self.assertRaisesRegex(ProjectError, "does not exist"):
                publish(project, "m", build(root, REPORT), root / "t.md", "es", ("01_A", "FV-MC-01_A"), "memo")


class ScaffoldTest(unittest.TestCase):
    def test_the_job_tree_is_created_without_overwriting(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp).resolve()
            (root / "README.md").write_text("mine", encoding="utf-8")
            editables.scaffold(root, "es")
            self.assertTrue((root / "02_Editables" / "07_Scripts").is_dir())
            self.assertTrue((root / "03_Entregables").is_dir())
            self.assertEqual((root / "README.md").read_text(encoding="utf-8"), "mine")
            self.assertIn("Alcance", (root / "ALCANCE.md").read_text(encoding="utf-8"))

    def test_both_languages_have_the_same_layout_keys(self):
        es, en = editables.layout("es"), editables.layout("en")
        self.assertEqual(set(es), set(en))
        self.assertEqual(set(es["issue"]), set(en["issue"]))
        self.assertEqual(len(es["tree"]), len(en["tree"]))


class IssueTest(unittest.TestCase):
    def _job(self, root, state="ok"):
        editables.scaffold(root, "es")
        project = project_with_editables(root)
        build_folder = project.build_path
        build_folder.mkdir(parents=True)
        (build_folder / "status.json").write_text(json.dumps({"state": state, "blockers": {"m": ["x"]} if state == "draft" else {}}),
                                                  encoding="utf-8")
        (root / "02_Editables" / "02_Planos" / "FV-DU-01_Unifilar.pdf").write_bytes(b"%PDF")
        (root / "02_Editables" / "02_Planos" / "FV-DU-01_Unifilar.dxf").write_bytes(b"0")
        (root / "01_Informacion_de_Entrada" / "01_Fotos" / "a.jpg").write_bytes(b"jpg")
        return project

    def test_a_draft_is_refused_unless_preliminary(self):
        from pvharness.issuing import issue
        with tempfile.TemporaryDirectory() as temp:
            project = self._job(Path(temp), "draft")
            with self.assertRaisesRegex(ProjectError, "draft"):
                issue.run(project, use_office=False, only=["drawings"])
            done = issue.run(project, use_office=False, only=["drawings"], preliminary=True)
            self.assertTrue(done.folder.name.startswith("Rev_0_"))

    def test_drawings_and_reference_carry_the_code_and_the_revision_folder_is_reused(self):
        from pvharness.issuing import issue
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp).resolve()
            project = self._job(root)
            first = issue.run(project, "1234-102-SO1", "1", use_office=False, only=["drawings", "reference"],
                              today=datetime.date(2026, 1, 2))
            self.assertEqual(first.folder.name, "Rev_1_2026-01-02")
            self.assertEqual([p.name for p in first.drawings], ["1234-102-SO1-FV-DU-01_Unifilar.pdf"])
            self.assertTrue((first.folder / "02_Documentacion_de_referencia" / "01_Fotos" / "a.jpg").is_file())
            again = issue.run(project, "1234-102-SO1", "1", use_office=False, only=["drawings"],
                              today=datetime.date(2026, 2, 3))
            self.assertEqual(again.folder, first.folder)

    def test_a_markdown_file_never_leaves(self):
        from pvharness.issuing import issue
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp).resolve()
            project = self._job(root)
            (root / "01_Informacion_de_Entrada" / "01_Fotos" / "notes.md").write_text("x", encoding="utf-8")
            with self.assertRaisesRegex(ProjectError, "no Markdown"):
                issue.run(project, use_office=False, only=["reference"])

    def test_the_quotation_is_copied_complete_inside_and_for_the_client(self):
        from pvharness.issuing import issue
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp).resolve()
            project = self._job(root)
            sheet = root / "02_Editables" / "04_Computo_y_Cotizacion" / "FV-PC-01_Planilla.xlsx"
            sheet.write_bytes(b"xlsx")
            project.issue["quotation"] = {"sheet": "04_Computo_y_Cotizacion/FV-PC-01_Planilla.xlsx",
                                          "unit_column": "N", "quantity_column": "O"}
            done = issue.run(project, "C", use_office=False, only=["quotation"])
            self.assertEqual(sorted(p.parent.name for p in done.quotation), ["03_Documentacion_interna", "04_Cotizaciones"])
            self.assertTrue(any("Excel not available" in w for w in done.warnings))

    def test_the_datasheets_of_the_input_folder_are_issued_as_an_annex_of_the_memos(self):
        from pvharness.issuing import issue
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp).resolve()
            self._job(root)
            words = editables.layout("es")
            sheets = root / "01_Informacion_de_Entrada" / "05_Hojas_de_Datos"
            self.assertTrue(sheets.is_dir())  # the job tree has the folder from the start
            self.assertEqual(issue.copy_datasheets(root, words, root / "out"), [])
            (sheets / "Modulo.pdf").write_bytes(b"%PDF")
            (sheets / "notes.txt").write_text("x", encoding="utf-8")
            written = issue.copy_datasheets(root, words, root / "out")
            self.assertEqual([(p.parent.name, p.name) for p in written], [("Anexo_Hojas_de_Datos", "Modulo.pdf")])

    @unittest.skipUnless(shutil.which("pandoc"), "pandoc not installed")
    def test_a_memo_becomes_a_word_document_with_the_code(self):
        try:
            import lxml  # noqa: F401
        except ImportError:
            self.skipTest("lxml not installed")
        from pvharness.issuing import issue
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp).resolve()
            project = self._job(root)
            publish(project, "m", build(root, "# Objeto\n\n| A | B |\n|---|---|\n| 1 | 2 |\n"), root / "t.md", "es",
                    ("01_A", "FV-MC-01_A"), "memo")
            done = issue.run(project, "1234-102-SO1", use_office=False, only=["documents"])
            self.assertEqual([p.name for p in done.documents], ["1234-102-SO1-FV-MC-01_A.docx"])
            with zipfile.ZipFile(done.documents[0]) as archive:
                body = archive.read("word/document.xml").decode("utf-8")
            self.assertIn("tblBorders", body)
            self.assertIn("pageBreakBefore", body)


class JobGivenByTheCallerTest(unittest.TestCase):
    """The coordinator says on every call where the job is (``--job``); the project file does not keep it."""

    def setUp(self):
        self.root = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.root, ignore_errors=True)

    def test_the_editable_tree_is_named_by_the_layout_of_the_language(self):
        self.assertEqual(editables.editable_folder("es"), "02_Editables")
        self.assertEqual(editables.editable_folder("en"), "02_Editables")

    def test_a_project_without_editables_gets_the_tree_of_the_job(self):
        job = self.root / "job"
        job.mkdir()
        settings = editables.for_job(None, job, "es")
        self.assertEqual(settings.root, (job / "02_Editables").resolve())

    def test_the_job_replaces_only_the_root_of_what_the_project_declares(self):
        project = project_with_editables(self.root, metadata={"company": "X"}, caption_style="Pie")
        job = self.root / "elsewhere"
        job.mkdir()
        settings = editables.for_job(project.editables, job, "es")
        self.assertEqual(settings.root, (job / "02_Editables").resolve())
        self.assertEqual((settings.metadata, settings.caption_style), ({"company": "X"}, "Pie"))

    def test_a_missing_job_folder_is_refused_and_never_created(self):
        with self.assertRaisesRegex(ProjectError, "does not exist"):
            editables.for_job(None, self.root / "missing", "es")
        self.assertFalse((self.root / "missing").exists())

    def test_the_command_line_gives_the_job_to_the_project(self):
        from pvharness import cli
        project = project_with_editables(self.root)
        job = self.root / "job"
        job.mkdir()
        moved = cli._at_job(project, str(job), "es")
        self.assertEqual(moved.editables.root, (job / "02_Editables").resolve())
        self.assertIs(cli._at_job(project, None, "es"), project)
        arguments = cli.build_parser().parse_args(["issue", "p", "--job", str(job)])
        self.assertEqual(arguments.job, str(job))
        self.assertEqual(cli.build_parser().parse_args(["run", "p", "--job", "j"]).job, "j")


class PathLengthTest(unittest.TestCase):
    def test_a_path_windows_cannot_open_is_refused_with_the_reason(self):
        from pvharness.issuing import word
        word.check_length(Path("C:/short.docx"), 259)
        with self.assertRaisesRegex(ProjectError, "characters and Windows accepts 40"):
            word.check_length(Path("C:/" + "x" * 50 + ".docx"), 40)


if __name__ == "__main__":
    unittest.main()
