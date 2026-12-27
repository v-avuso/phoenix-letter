# How Phoenix Letter is built

A Typst package without dependencies. It knows nothing about Obsidian, which has an adapter of its own, nor about the
command, which brings the only package in use: one that reads Markdown.

`lib.typ` reads like a table of contents. The files in `src/` each have one job:

| File | Job |
| --- | --- |
| `din5008.typ` | Every measure of the standard. Another form means other values here. |
| `style.typ` | Every choice of taste: font, sizes, colours, distances |
| `page.typ` | The sheet, the page number, and placing something at a point of the sheet |
| `first-page.typ` | Sender, return address, recipient, reference and date, marks |
| `body.typ`, `closing.typ` | Subject and text, closing and name, enclosures |
| `input.typ` | What a letter needs, and what doesn't fit |
| `content.typ`, `date.typ` | Reading text, address lines and dates |
| `note.typ` | Takes a Markdown file apart: fields and text |

Every line is a box as high as its step, whatever the size of its font. So all distances are plain differences between baselines,
and no size needs a correction of its own.

## Letters from Markdown

Two ways lead to `letter-from-note` in `lib.typ`, so they can't drift apart:

- **Obsidian:** the plugin Omd2Typst turns a note into Typst and calls `template(fm, doc)` of the adapter.
- **The command:** `bin/phoenix-letter` starts Typst with `cli/letter.typ`, which reads the file with Typst's own YAML and the
  package [cmarker](https://typst.app/universe/package/cmarker). It won over pandoc, which reads as much but is 300 MB large
  instead of 0.1. Its quotation marks are English only, so Typst sets them.

`letter-from-note`

- passes on only the fields it knows. Everything else in a note stays out of the PDF, though the plugin can write it into its
  `.typ` file.
- makes the highest heading of a note the first level. Many notes begin with `##`, and an accessible PDF has to begin at
  the first level. It counts the levels of the source, because asking for the changed ones would never settle.

Address lines such as "29. Abteilung" look like a numbered list to Markdown and to Typst. The template turns them back into
plain lines before Typst makes a list of them. Doing it later leaves broken list tags in the PDF.

## Tests

```sh
python3 tests/run.py [path/to/omd-to-typst/main.js]
```

Needs Git, Typst, Liberation Sans and Poppler. The tests use the package as others download it, so without what
`.gitattributes` leaves out. With the path of the installed plugin the tests also export a real Markdown letter and
check positions, tags and hidden fields of the PDF. That part needs Node, pypdf and veraPDF. Everything runs in temporary
folders. `tests/omd2typst.cjs` edits its copy of the adapter on purpose, so never give it a real vault.

Obsidian itself is replaced by a stand-in there: whether its menus find the template, only a click in Obsidian shows.
