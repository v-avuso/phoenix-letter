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

/// The usual sender from the settings, for a letter that names none. A letter by somebody else never gets a part of it.
#let with-sender(fields, settings) = {
  if "sender_name" in fields { return fields }
  let usual = settings.at("sender", default: (:))
  let value(key) = {
    let value = usual.at(key, default: "")
    demand(type(value) == str, key + " in den Einstellungen gehört in Anführungszeichen.")
    value.trim()
  }
  let address = (value("street"), value("town")).filter(line => line != "").join(", ")
  let filled = letter-fields((sender_name: value("name"), sender_address: address, sender_extra: value("contact")))
  let missing = ("name", "street", "town").filter(key => value(key) == "")
  if "sender_address" in fields { missing = missing.filter(key => key == "name") }
  // The command knows where the settings lie, so it makes a sentence of this.
  demand(missing.len() == 0, "settings " + missing.join(", "))
  filled + fields
}
