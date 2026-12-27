#import "input.typ": demand

#let head = regex("(?s)^\u{FEFF}?---[ \t]*\r?\n(.*?\r?\n)---[ \t]*(\r?\n|$)")

/// YAML reads 0123 or 1.10 as numbers and would change them. Whole numbers survive, other values have to be text.
#let as-text(key, value) = {
  if value == none or type(value) == str { return value }
  if type(value) == int { return str(value) }
  demand(false, key + " ist kein reiner Text. In Anführungszeichen setzen oder mit | über mehrere Zeilen schreiben.")
}

#let known = (
  "sender_name", "sender_address", "sender_extra", "recipient", "subject", "date", "reference", "enclosures",
  "signature", "language",
)

/// Only fields of a letter, as text. A field without a value counts as missing, so that a default can fill it.
#let letter-fields(values, allowed: known) = {
  demand(type(values) == dictionary, "Die Felder oben im Brief sind kein YAML der Form \"feld: Wert\".")
  let fields = (:)
  for (key, value) in values {
    if key in allowed and value not in (none, "") { fields.insert(key, as-text(key, value)) }
  }
  fields
}

/// Takes a Markdown file apart: the fields between the two lines of dashes, and the text.
#let parts(source) = {
  let found = source.match(head)
  demand(found != none, "Oben im Brief fehlen die Felder zwischen zwei Zeilen mit ---.")
  (fields: letter-fields(yaml(bytes(found.captures.first()))), text: source.slice(found.end))
}

/// The usual sender, for letters that name none.
#let sender-fields(source) = letter-fields(
  yaml(bytes(source)),
  allowed: ("sender_name", "sender_address", "sender_extra"),
)
