// The letter of the command `phoenix-letter`: a Markdown file with its fields on top, the same as an Obsidian note.
#import "@preview/cmarker:0.1.10"
#import "../lib.typ": letter-from-note
#import "../src/input.typ": demand
#import "../src/note.typ": parts, sender-fields

#let (fields, text) = parts(read(sys.inputs.letter))
#let defaults = if "sender" in sys.inputs { sender-fields(read(sys.inputs.sender)) } else { (:) }

// Only pictures beside the letter or below: a letter from elsewhere can't pull in other files.
#let picture(source, alt: none, ..size) = {
  demand(
    not source.starts-with("/") and ".." not in source.split("/") and "://" not in source,
    "Das Bild " + source + " muss im Ordner des Briefs liegen.",
  )
  image(sys.inputs.folder + "/" + source, alt: alt, ..size)
}

#demand("subject" in fields, "subject fehlt. Betreff ergänzen, er ist auch der Titel der PDF.")
// Typst knows the quotation marks of each language, the Markdown package only the English ones. Marks that the author
// typed as „ and “ stay.
#show "\"": smartquote()
#show "'": smartquote(double: false)
#show "...": "…"
#show " -- ": " – "
#show: letter-from-note.with(defaults + fields)
#cmarker.render(
  text,
  smart-punctuation: false,
  raw-typst: false,
  set-document-title: false,
  heading-labels: none,
  scope: (image: picture),
)
