// The letter of the command `phoenix-letter`: a Markdown file with its fields on top, the same as an Obsidian note.
#import "../lib.typ": letter-from-note
#import "../src/input.typ": demand
#import "../src/markdown.typ": markdown
#import "../src/note.typ": parts, with-sender

#let (fields, text) = parts(read(sys.inputs.letter))
#demand("subject" in fields, "subject fehlt. Betreff ergänzen, er ist auch der Titel der PDF.")
#let settings = if "settings" in sys.inputs { toml(sys.inputs.settings) } else { (:) }

// Typst sets the quotation marks of each language. Marks that the author typed as „ and “ stay.
#show "\"": smartquote()
#show "'": smartquote(double: false)
#show "...": "…"
#show " -- ": " – "
#show: letter-from-note.with(with-sender(fields, settings))
#markdown(text)
