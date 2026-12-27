# Phoenix Letter: exploratory directions

These are ideas for investigation, not an approved roadmap or implementation
specification. Keep the accepted template usable independently of any application.

## Possible standalone application

A minimalist desktop tool could let ordinary users paste
Markdown and save a professional letter with fully local processing.

- One main multiline Markdown field, with a hint such as “Paste your letter here,
  for example from ChatGPT.” A small gear opens settings; clearly separate
  “Generate PDF” from “Save PDF”. Keep cognitive load low and avoid an installation
  wizard where reasonably possible.
- Sender/frontmatter defaults live in settings rather than permanent main-window
  fields, normally configured once and persisted across launches. Font/formatting
  choices could follow after user research.
- Explore portable `phoenix-letter.exe` beside human-readable
  `phoenix-letter-configuration.toml`; their shared prefix groups them alphabetically.
  Use the executable directory only when writable, with an application-data fallback.
  Never modify the executable to store preferences.
- Investigate a native Rust GUI embedding Typst libraries, the template, suitable
  fonts and license notices. Avoid requiring an installed Typst CLI or Omd2Typst.
  Explore Windows/Linux/macOS builds and self-contained distribution.

**Where the window stands:** built, tested and parked on the branch `window`, see `docs/WINDOW.md` there. It is not installed before the
publication, as the owner writes letters through agents.

## Two downloads

The owner's idea, 27 December 2026, for the publication: a full one with a smaller Typst inside, and a light one that uses an installed
Typst. No program that chooses between them. Typst's own code stays unchanged.

Measured with Typst 0.15.1 on x86-64 Linux. All three wrote the same example letter, compared as text and as a picture at 100 dpi:

| | Program | With `xz -9` |
| --- | --- | --- |
| Typst as nixpkgs builds it | 49.8 MB | 15.7 MB |
| `--no-default-features` (no built-in fonts, no web server), built for size | 27.2 MB | 8.3 MB |
| About 60 lines of ours around Typst's library, only PDF and PNG, built for size | 25.9 MB | 7.9 MB |

- **Built for size:** `opt-level = "z"`, `lto = "fat"`, `codegen-units = 1`, `panic = "abort"`, `strip = true`. A letter takes 20 ms instead of 16.
- **The second one is enough:** it needs no code of ours. Less than that would mean changing Typst.
- **It comes along:** Liberation Sans (4.2 MB for the whole family), and the licences and Typst's `NOTICE`.
- **The price:** our own build for each version of Typst, security fixes included. So Phoenix OS keeps the one from nixpkgs.

## Other templates

The owner's idea, 27 December 2026, also for the publication: a line in `settings.toml` names another template, which lies in the same folder.
The size stays the same, as all of Typst's language is there anyway. To settle first: how a template gets the fields and the text, because others will rely on
it, and how to say that a template by somebody else is a program, which only a sandbox like the one of Phoenix OS confines.

Each direction needs its own usability, packaging, licensing and
maintenance assessment before implementation.
