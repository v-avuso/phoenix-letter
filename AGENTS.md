# Phoenix Letter maintenance

- The folder is the package. Keep `@local/phoenix-letter:0.1.0`, the parameters of `phoenix-letter` and the adapter's name
  `phoenix-letter` stable: letters and vaults use them.
- Read [the design](docs/DESIGN.md) before you change how a letter looks, and update its reasons. How it is built:
  [TECHNICAL.md](docs/TECHNICAL.md).
- **Own work only:** the template imports no package and copies nothing. Don't look things up in other letter templates and
  then write them here; take measures from the standard and behaviour from Typst's documentation.
- **No outside code:** never take over a pull request, commit or patch from others, not even
  a good fix. Commercial licences are planned, so every line must be V's own. Use the
  description and write the fix yourself. Only code in a report whose
  [form](.github/ISSUE_TEMPLATE/report.yml) has the terms ticked may be used, no later comments.
- **New dependency, font or copied snippet:** first ask whether it is needed. Its licence has to allow selling; list it in
  [THIRD-PARTY.md](THIRD-PARTY.md). No copyleft (GPL, AGPL) and no "noncommercial" parts. Omd2Typst is AGPL: use it, never
  copy from it.
- Better no letter than a wrong one: missing or too long data stops with a message in German that names the field.
- Measure distances between baselines. The boxes that Poppler reports differ with the size of the text.
- Test with [tests/run.py](tests/run.py), and with the installed Omd2Typst plugin after changes to the adapter or to anything a
  screen reader reads.
- `LICENSE.md` is the official text of PolyForm Noncommercial 1.0.0. Never edit it.
- Examples are friendly and invented, here and in commit messages. No real letters,
  addresses or legal cases.
- After a visible change, render the README picture again:
  `nix shell nixpkgs#mupdf-headless nixpkgs#python3 -c python3 docs/render-example.py`. Pictures stay
  text (SVG): the deployment of Phoenix refuses binary files.
