# The command `phoenix-letter`

Turns a Markdown file with a few fields on top into a letter. `phoenix-letter --help` lists all it can do.

```sh
phoenix-letter letter.md             # letter.pdf beside it, or letter-2.pdf if that exists already
phoenix-letter --preview letter.md   # only pictures of the pages, in a temporary folder
phoenix-letter --example             # a letter to start from
phoenix-letter --settings            # where your settings lie
```

It is a Bash script for Linux and needs Typst and Liberation Sans. To call it from everywhere, link it into a folder of your `PATH`:
`ln -s "$PWD/bin/phoenix-letter" ~/.local/bin/`.

## The fields

The same as [in Obsidian](OBSIDIAN.md#fields-of-a-note), so one file works in both. `subject` is required here, because it is the
title that screen readers announce. Other fields are ignored.

**The usual sender** stands once in `settings.toml`. `phoenix-letter --settings` makes this file with empty fields and says where it
lies, and so does the first letter that needs it:

```toml
[sender]
name    = "Erika Beispiel"
street  = "Musterstraße 12"
town    = "12345 Musterstadt"
contact = "erika@example.org"
```

- A letter with a `sender_name` of its own takes nothing from there.
- It lies in `~/.config/phoenix-letter/`, or in the folder that the variable `PHOENIX_LETTER_FOLDER` names.
- Obsidian doesn't read it.

## The text

Paragraphs, headings (`##`), lists, `**bold**`, `*italics*` and `[links](https://example.org)`. Two spaces or a backslash at the end of a
line begin a new line, and a backslash before a sign keeps it as it is. Tables, pictures, code, quotes, footnotes and HTML stop with a
message instead of standing in the letter half-read. Obsidian can do some of them.

## What it does with your files

- It only reads the letter and never replaces a file. A PDF that you have signed keeps its name.
- Something is missing or doesn't fit? One line says what, and no PDF is made.
- The PDF passes the PDF/UA-1 checks of Typst, or there is none.

## For AI agents

[`skill/SKILL.md`](../skill/SKILL.md) explains the way from the facts to the PDF. Claude Code finds it through a link:

```sh
ln -s "$PWD/skill" ~/.claude/skills/phoenix-letter
```

Phoenix OS installs both by itself, and runs the command in a sandbox: it sees the given letter and its own folder, nothing else, and has no network.
