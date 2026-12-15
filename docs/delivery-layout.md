# Delivery layout: editable tree and issue

A real job is delivered with the layout of the user's reference projects: one job folder with the client's
templates, the input information, the editable tree and one folder per issued revision. The harness writes its
documents in the editable tree on every run and issues a revision on request. Nothing here names a client: cover
metadata, Word templates, titles and header patterns are project data.

## Job tree

`python harness.py layout <job> [--lang en]` creates (never overwrites):

```text
<job>/
    00_Plantillas_Cliente/        client templates: Word template, quotation sheet, title blocks
    01_Informacion_de_Entrada/    01_Fotos, 02_Planos_del_Cliente, 03_Especificaciones, 04_Referencias, 05_Hojas_de_Datos
    02_Editables/                 01_Calculos_y_Memorias, 02_Planos, 03_Pliego, 04_Computo_y_Cotizacion,
                                  05_Cronograma, 06_Modelo_3D, 07_Scripts, 08_Simbolos
    03_Entregables/               Rev_<rev>_<date>/ per issue
    README.md, ALCANCE.md         job sheet and scope, to be filled in by the user
```

The photovoltaic project (hidden `.pvharness/`) may live anywhere; it points at the editable tree.

## Editable tree (`editables` in project.json)

```json
"editables": {
  "root": "../02_Editables",
  "metadata": {"company": "...", "manager": "...", "author": "...", "subject": "...", "status": "..."},
  "word_templates": {"default": "../00_Plantillas_Cliente/plantilla.docx", "memo-01-solar": "..."},
  "titles": {"technical-specification": "FV-PET-001_..."},
  "documents": {"memo-01-solar": {"title": "MC 01: ...", "description": "...", "keywords": ["..."]}},
  "caption_style": "caption"
}
```

Paths are relative to the project directory. On every run each document goes to:

| Kind (`kind` in the manifest or document) | Folder |
|---|---|
| `memo` (default) | `01_Calculos_y_Memorias/<delivery folder>/<delivery name>.md` |
| `specification` | `03_Pliego/<delivery name>.md` |
| `lists` | `04_Computo_y_Cotizacion/<delivery name>.md` |

beside `assets/` (figures), `00_config/00_01_portada.md` (cover metadata, YAML), `00_config/00_02_indice.md`
(`toc: true`), `00_config/plantilla.docx` (copied once from `word_templates`) and `.ztr-directory` (the project file
of the Markdown editor: file order and export title, `<delivery name>` in capitals unless `titles` says otherwise).

Cover wording: every document ships `cover.<language>.json` (category, title, description, keywords) beside its
template; what `documents` declares for a document prevails, and `metadata` fills the rest.

### Specification chapters

The client's tender template splits the specification into chapter files. Declare them in order:

```json
"specification": {"chapters": [
  {"file": "No_Editar/01_01_Introduccion.md"},
  {"file": "01_02_Responsables.md"},
  {"file": "04_01_Especificaciones_Tecnicas_Particulares.md", "title": "Especificaciones Técnicas Particulares"},
  {"file": "04_06_Marco_Normativo.md", "sections": ["Normas aplicables"], "level": 2, "title": "Marco normativo"},
  {"file": "04_09_Verificaciones_y_Ensayos.md", "sections": ["Ensayos y puesta en marcha", "Recepción"], "level": 2}
]}
```

- `sections`: top-level headings of the specification of the pipeline, moved to `level`; `title` renames the first.
  Every section goes to exactly one chapter: a section left out or a heading that does not exist stops the run.
- A chapter with only `title` holds that heading. A chapter with neither is the client's or the user's: it is never
  written; when missing it gets an empty placeholder that the user fills.
- The editor project lists the chapters in order after cover and index; links of a chapter in a subfolder
  (`No_Editar/assets/...`) are resolved at issue.

- When the Word template numbers its headings (`numPr` in `Heading1`), heading numbers are removed from the Markdown.
- A figure followed by its caption block loses its alternative text and the block takes `caption_style`.
- The document is always rewritten (it is a result of the pipeline). Cover, index and editor project are rewritten
  only while they hold what the harness wrote (hashes in `.pvharness/published/editables.json`); the template copy is
  never rewritten. A simulation never writes in the editable tree.

## Job given by the caller (`--job`)
In a coordinated project the coordinator, not this harness, knows where the client's job is: it keeps the job of
each language in its own project file and gives it on every call. `run <project> --job <job>` writes the editable
documents in `<job>/02_Editables/` (the folder the layout of the language names), and `issue <project> --job <job>`
issues the revision in `<job>/03_Entregables/`. The project file then needs no `editables.root`: when it declares an
`editables` block, the job replaces only its root and keeps the covers, Word templates, titles and chapters. The job
folder must exist (`layout` creates it); nothing about it is stored in `.pvharness/`. Without `--job`, the root of
`editables` is used as before.

On Windows without long paths a file of more than 259 characters cannot be written; the issue refuses it with the
length and asks for a shorter job folder or shorter titles (`editables.titles`), instead of failing as "not found".

## Issue

`python harness.py issue <project> --code TAREA-UBICACION-SO --rev 0 [--preliminary] [--only documents drawings
quotation reference] [--no-office]`

```text
03_Entregables/Rev_<rev>_<date>/            an existing folder of the same revision is updated
    01_Documentacion_licitatoria/
        01_Pliegos  02_Memorias  03_Planos  04_Cotizaciones  05_Cronograma  06_Adendas  07_Circulares
    02_Documentacion_de_referencia/         01_Fotos and 02_Planos_del_Cliente, as received
    03_Documentacion_interna/               complete quotation sheet
```

- Documents: every folder of `03_Pliego` and `01_Calculos_y_Memorias` with a `.ztr-directory` is exported by pandoc
  with its `00_config/plantilla.docx` to `<code>-<title>.docx` (cover from the template, contents on their own page,
  bordered tables with repeated header, centred figures and captions); then Word updates the contents and exports the
  PDF. Without Word the PDF is missing and a warning says so.
- Headers and footers: `issue.header_replacements`, a list of `{"pattern": regex, "replace": "Code: {code}-{document}"}`;
  `{code}`, `{document}` (FV-MC-01) and `{task}` (first part of the code) are available. `issue.text_replacements`
  applies the same to the Markdown sources (for example, to prefix drawing codes in the specification).
- Drawings: PDF and DWG of `02_Planos`, prefixed with the code. Converting DXF to DWG and writing the code in the title
  block belong to the drawing harness.
- Quotation: `issue.quotation` = `{"sheet": "04_Computo_y_Cotizacion/<file>.xlsx", "first_row": 16,
  "unit_column": "N", "quantity_column": "O", "formula_column": "Q", "notes_column": "U", "lump_sum": "gl",
  "end_text": "...", "end_column": "E", "end_offset": 6, "notes_remove": ["regex"]}`. The internal copy is complete;
  the client copy, through Excel, keeps 1 in lump-sum rows and blanks the other quantities.
- Quantities from the lists: with `"fill_from_lists": true` every row whose `items_column` (default `notes_column`)
  matches `items_pattern` (default `BOM\s+([\w.]+)`) takes the quantity of the item numbered (`item`) in the lists of
  the last run, in the internal copy, before the client copy is made. Items absent from the sheet, items still to be
  defined (their row is left as it was) and every changed quantity are reported. The editable sheet is not touched.
- No `.md`, script, JSON, log or hidden file may leave: the issue fails if one is found.
- A project whose `status` is `draft` is refused unless `--preliminary` (rule 21 and 24: the delivery auditor, the
  user and the council approve a real issue).

Requires pandoc and lxml; Word and Excel through PowerShell when present (`--no-office` skips them).

## Datasheet annex
The datasheets of the main equipment (modules, inverters, protections) that the user keeps as PDF in
`01_Informacion_de_Entrada/05_Hojas_de_Datos` are issued with the memos, in `02_Memorias/Anexo_Hojas_de_Datos`
(`05_Datasheets` and `Annex_Datasheets` in English). With none there the issue warns that the memos go without that
annex. The memos keep their own annexes (input data, graphic evidence, verification tables): decided by the owner,
CHG-244.
