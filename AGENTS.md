# Phoenix Letter maintenance

- The folder is the package. Keep `@local/phoenix-letter:0.1.0`, the parameters of `phoenix-letter` and the adapter's name
  `phoenix-letter` stable: letters and vaults use them.
- Read [the design](docs/DESIGN.md) before you change how a letter looks, and update its reasons. How it is built:
  [TECHNICAL.md](docs/TECHNICAL.md).
- **Own work only:** the template imports no package and copies nothing.
  Don't look things up in other letter templates and then write them here; take measures from the standard and behaviour from Typst's documentation.
- **No outside code:** never take over a pull request, commit or patch from others, not even
  a good fix: a hidden security hole in outside code is hard to spot. Use the
  description and write the fix yourself, also if a report has code in it.
- **New dependency, font or copied snippet:** first ask whether it is needed. Its licence has to fit the MIT licence; list it in
  [THIRD-PARTY.md](THIRD-PARTY.md). No copyleft (GPL, AGPL) and no "noncommercial" parts. Omd2Typst is AGPL: use it, never
  copy from it.
- User data safety comes first: never modify, overwrite or delete original files. Every change must keep the data safety tests passing
  (`tests/cli.py`).
- Better no letter than a wrong one: missing or too long data stops with a message in German that names the field.
- Measure distances between baselines. The boxes that Poppler reports differ with the size of the text.
- **The main checkout may be in daily use:** where the owner's computer reads the template from it, each saved edit shows in the
  next letter. So work in a worktree in `.claude/worktrees/`, and merge into `main` once the tests pass.
- **The skill** in `skill/` and the command are installed together with Phoenix OS, so an edit of either shows after the next
  installation. The template that Obsidian reads is live. Changed skill or command? Let a fresh agent write a made-up letter
  with nothing but the skill.
- `src/markdown.typ` reads what a letter needs and refuses the rest. A sign more: a test first, and the refusal stays for all others.
- **What others get** is the folder without everything that [.gitattributes](.gitattributes) marks with `export-ignore`: tests,
  documents, rules for agents. The template never needs one of those, and a new file of that kind gets a line there.

## Tests

`nix shell nixpkgs#{typst,python3,poppler-utils} -c python3 tests/run.py`, with Liberation Sans installed. It tests the package as
others get it, uncommitted work included.

After a change to the adapter or to anything a screen reader reads, also with the real converter. MAIN is the `main.js` of an
installed Omd2Typst, which is only read:

```sh
nix shell --impure --expr 'with import <nixpkgs> { }; [ typst poppler-utils nodejs verapdf (python3.withPackages (p: [ p.pypdf ])) ]' \
  -c python3 tests/run.py MAIN
```

- Compile what the converter really makes, not only a Typst file of your own. That it compiles as PDF/UA doesn't prove a good reading
  order: veraPDF's report and the text of the PDF belong to it.
- Omd2Typst 0.9.0 flattens nested YAML and reads values of several lines as Typst. Keep the list of fields in the
  adapter explicit: a note can hold private ones.
- The plugin's inline frontmatter is a template for new notes, no default at export. Check the installed plugin before you change
  a key.
- Not shown by any test: whether Obsidian lists the template. Only a click there does.

## The rest

- `phoenix.nix` is all that knows about Phoenix OS.
- `LICENSE` is the official text of the MIT licence. Never edit it.
- Examples are friendly and invented, here and in commit messages. No real letters,
  addresses or legal cases.
- After a visible change, render the README picture again:
  `nix shell nixpkgs#mupdf-headless nixpkgs#python3 -c python3 docs/render-example.py`. Pictures stay
  text (SVG), so that a diff shows what changed. Phoenix OS refuses other files, unless `.gitattributes` leaves them out.
- **Commits:** `type(scope): summary`, one purpose each. The body says why: `Problem:`, `Intent:`, `Approach:` with what was
  rejected, `Sources:`. A small change needs one line. Move files in a commit of their own.
- The history begins on 24 December 2026, when the template was written anew. Never bring in anything older.
- Push, release or publish only when the owner asks for it.
