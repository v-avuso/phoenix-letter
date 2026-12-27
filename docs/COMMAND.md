# The command `phoenix-letter`

Turns a Markdown file with a few fields on top into a letter. `phoenix-letter --help` lists all it can do.

```sh
phoenix-letter letter.md             # letter.pdf beside it, or letter-2.pdf if that exists already
phoenix-letter --preview letter.md   # only pictures of the pages, in a temporary folder
phoenix-letter --example             # a letter to start from
```

It is a Bash script for Linux and needs Typst and Liberation Sans. To call it from everywhere, link it into a folder of your `PATH`:
`ln -s "$PWD/bin/phoenix-letter" ~/.local/bin/`.

## The fields

The same as [in Obsidian](OBSIDIAN.md#fields-of-a-note), so one file works in both. `subject` is required here, because it is the
title that screen readers announce. Other fields are ignored.

**The usual sender** can stand once in `~/.config/phoenix-letter/sender.yaml`. Letters then leave it out, and one that names
another sender keeps that one:

```yaml
sender_name: Erika Beispiel
sender_address: Musterstraße 12, 12345 Musterstadt
sender_extra: erika@example.org
```

Obsidian doesn't read this file.

## What it does with your files

- It only reads the letter and never replaces a file. A PDF that you have signed keeps its name.
- Something is missing or doesn't fit? One line says what, and no PDF is made.
- Pictures have to lie in the folder of the letter or below.
- The PDF passes the PDF/UA-1 checks of Typst, or there is none. So a picture needs a description: `![Garden](garden.png)`.

## For AI agents

[`skill/SKILL.md`](../skill/SKILL.md) explains the way from the facts to the PDF. Claude Code finds it through a link:

```sh
ln -s "$PWD/skill" ~/.claude/skills/phoenix-letter
```

Phoenix OS installs command and link by itself.
