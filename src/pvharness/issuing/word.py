"""Markdown editor project (``.ztr-directory``) -> Word document with the client's template, through pandoc.

Pandoc leaves tables without borders, images aligned left and the table of contents right after the cover; the
client's documents carry bordered tables with a repeated header, centred figures and captions, and the contents on a
page of their own. The code of the document is written in the headers and footers inherited from the template."""
import json
import os
import re
import shutil
import subprocess
import zipfile
from pathlib import Path

from pvharness.core.errors import HarnessError, ProjectError

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
DOCUMENT_ID = re.compile(r"^[A-Z]{1,3}-[A-Z]{2,4}-\d+")


class IssueError(HarnessError):
    pass


def _etree():
    try:
        from lxml import etree
    except ImportError as error:  # pragma: no cover - depends on the machine
        raise IssueError("the issue needs lxml: pip install lxml") from error
    return etree


def editor_project(folder):
    return json.loads(Path(folder, ".ztr-directory").read_text(encoding="utf-8"))["project"]


def document_id(title):
    found = DOCUMENT_ID.match(title)
    if not found:
        raise IssueError(f"the title {title!r} does not start with a document code such as FV-MC-01")
    return found.group(0)


def substitute(text, rules, values):
    """Apply the declared replacements; ``{code}``, ``{document}`` and ``{task}`` take the issue values."""
    for rule in rules:
        text = re.sub(rule["pattern"], rule["replace"].format(**values), text)
    return text


def _rewrite(docx, change):
    with zipfile.ZipFile(docx) as archive:
        parts = {item.filename: archive.read(item.filename) for item in archive.infolist()}
    change(parts)
    with zipfile.ZipFile(docx, "w", zipfile.ZIP_DEFLATED) as archive:
        for name, data in parts.items():
            archive.writestr(name, data)


def headers(docx, rules, values):
    """Write the issue values in the paragraphs of the headers and footers that match a declared pattern."""
    if not rules:
        return
    etree = _etree()

    def change(parts):
        for name, data in list(parts.items()):
            if not re.match(r"word/(header|footer)\d+\.xml$", name):
                continue
            root = etree.fromstring(data)
            for paragraph in root.iter(W + "p"):
                texts = [t for t in paragraph.iter(W + "t") if next(t.iterancestors(W + "p")) is paragraph]
                if not texts:
                    continue
                old = "".join(t.text or "" for t in texts)
                new = substitute(old, rules, values)
                if new != old:
                    texts[0].text = new
                    for t in texts[1:]:
                        t.text = ""
            parts[name] = etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)
    _rewrite(docx, change)


def _borders(etree, root):
    for table in root.iter(W + "tbl"):
        if next(table.iter(W + "drawing"), None) is not None:  # a table that only holds a figure
            continue
        properties = table.find(W + "tblPr")
        for old in properties.findall(W + "tblBorders") + list(table.iter(W + "tcBorders")):
            old.getparent().remove(old)
        borders = etree.Element(W + "tblBorders")
        for side in ("top", "left", "bottom", "right", "insideH", "insideV"):
            etree.SubElement(borders, W + side, {W + "val": "single", W + "sz": "4", W + "space": "0", W + "color": "000000"})
        after = [W + n for n in ("shd", "tblLayout", "tblCellMar", "tblLook", "tblCaption", "tblDescription")]
        following = next((e for e in properties if e.tag in after), None)
        if following is None:
            properties.append(borders)
        else:
            following.addprevious(borders)
        first = table.find(W + "tr")
        if first is not None:  # the header row repeats on every page
            row = first.find(W + "trPr")
            if row is None:
                row = etree.Element(W + "trPr")
                first.insert(0, row)
            if row.find(W + "tblHeader") is None:
                etree.SubElement(row, W + "tblHeader")


def _centre(etree, root):
    tail = [W + n for n in ("textDirection", "textAlignment", "textboxTightWrap", "outlineLvl", "divId", "cnfStyle",
                            "rPr", "sectPr", "pPrChange")]
    middle = [W + n for n in ("contextualSpacing", "mirrorIndents", "suppressOverlap")]
    for paragraph in list(root.iter(W + "p")):
        image = next(paragraph.iter(W + "drawing"), None) is not None
        text = "".join(t.text or "" for t in paragraph.iter(W + "t")).strip()
        style = paragraph.find(W + "pPr/" + W + "pStyle")
        caption = style is not None and "Caption" in style.get(W + "val")
        if not ((image and not text) or caption):
            continue
        properties = paragraph.find(W + "pPr")
        if properties is None:
            properties = etree.Element(W + "pPr")
            paragraph.insert(0, properties)
        for old in properties.findall(W + "jc") + properties.findall(W + "ind"):
            properties.remove(old)
        following = next((e for e in properties if e.tag in tail), None)
        indent = etree.Element(W + "ind", {W + "left": "0", W + "right": "0", W + "firstLine": "0"})
        justify = etree.Element(W + "jc", {W + "val": "center"})
        before_indent = next((e for e in properties if e.tag in middle), following)
        for new, reference in ((indent, before_indent), (justify, following)):
            if reference is None:
                properties.append(new)
            else:
                reference.addprevious(new)


def _page_break_before(etree, paragraph):
    properties = paragraph.find(W + "pPr")
    if properties is None:
        properties = etree.Element(W + "pPr")
        paragraph.insert(0, properties)
    position = sum(1 for e in properties if e.tag in (W + "pStyle", W + "keepNext", W + "keepLines"))
    properties.insert(position, etree.Element(W + "pageBreakBefore"))


def layout(docx):
    """Contents on a page of their own, bordered tables, centred figures and captions."""
    etree = _etree()

    def change(parts):
        root = etree.fromstring(parts["word/document.xml"])
        body = root.find(W + "body")
        contents = body.find(W + "sdt")
        if contents is not None:
            _page_break_before(etree, contents.find(W + "sdtContent").find(W + "p"))
            following = next(contents.itersiblings(W + "p"), None)
            if following is not None:
                _page_break_before(etree, following)
            body.insert(body.index(contents), etree.Element(W + "p"))  # Word ignores a break in the first paragraph
        _borders(etree, root)
        _centre(etree, root)
        parts["word/document.xml"] = etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)
    _rewrite(docx, change)


RELATIVE_LINK = re.compile(r"(!?\[[^\]]*\]\()(?![a-zA-Z][\w+.-]*:|/|#)(?:\./)?")


def rebase(text, parent):
    """Links of a file kept in a subfolder (a chapter of the client's template) made relative to the document
    folder, where pandoc looks for them."""
    if parent in ("", "."):
        return text
    def relative(match):
        # a link already written from the document folder (``./No_Editar/assets/...``) is left as it is
        rest = text[match.end():]
        return match.group(1) if rest.startswith(parent + "/") else match.group(1) + parent + "/"
    return RELATIVE_LINK.sub(relative, text)


MAX_PATH = 259  # Windows without long paths: 260 characters, the last one the terminating null


def check_length(path, limit=MAX_PATH if os.name == "nt" else None):
    """Refuse, with the reason, a file whose full path Windows (or Word) cannot open; it would fail as 'not found'."""
    if limit is None:
        return
    length = len(str(Path(path).resolve()))
    if length > limit:
        raise ProjectError(f"{path}: the path has {length} characters and Windows accepts {limit}; move the job to a "
                           "shorter folder or shorten the titles ('editables.titles')")


def export(folder, destination, values, words, settings, work):
    """Write ``<code>-<title>.docx`` from the editor project in ``folder``; returns its path."""
    if not shutil.which("pandoc"):
        raise IssueError("the issue needs pandoc on the PATH (https://pandoc.org)")
    folder = Path(folder)
    project = editor_project(folder)
    title = project["title"]
    values = dict(values, document=document_id(title))
    sources = []
    for index, relative in enumerate(project["files"]):
        if relative.endswith(words["cover"]):  # the cover comes from the template
            continue
        text = substitute((folder / relative).read_text(encoding="utf-8"), settings.get("text_replacements", []), values)
        text = rebase(text, Path(relative).parent.as_posix())
        source = Path(work) / f"{values['document']}_{index:02d}.md"
        source.write_text(text + "\n\n", encoding="utf-8")
        sources.append(str(source))
    docx = Path(destination) / f"{values['code']}-{title}.docx"
    check_length(docx)
    docx.parent.mkdir(parents=True, exist_ok=True)
    command = ["pandoc", *sources, "-f", "markdown-implicit_figures", "-o", str(docx), "--toc", "--toc-depth=2",
               "--metadata", f"toc-title={words['toc_title']}", "--metadata", f"lang={words['locale']}",
               "--resource-path", str(folder)]
    template = folder / words["config"] / words["template"]
    if template.is_file():
        command += ["--reference-doc", str(template)]
    done = subprocess.run(command, capture_output=True, text=True, encoding="utf-8", cwd=folder)
    if done.returncode or "Could not fetch" in done.stderr:
        raise IssueError(f"pandoc {title}: {done.stderr.strip()}")
    headers(docx, settings.get("header_replacements", []), values)
    layout(docx)
    return docx
