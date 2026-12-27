#let sequence = [].func()

#let plain-text(value) = {
  if value == none { return "" }
  if type(value) == str { return value }
  if type(value) != content { return repr(value) }
  if value.has("text") { return value.text }
  if value.has("children") { return value.children.map(plain-text).join(default: "") }
  if value.has("body") { return plain-text(value.body) }
  if value.has("child") { return plain-text(value.child) }
  if value.func() == smartquote { return if value.at("double", default: true) { "\"" } else { "'" } }
  if value in ([ ], linebreak(), parbreak()) { return " " }
  "\u{FFFC}" // stands for an object without text, such as a picture
}

#let is-blank(value) = plain-text(value).trim() == ""

#let or-none(value) = if not is-blank(value) [#value]

/// Keeps the lines of an address as they were written. Typst would read "29. Abteilung" at the start of
/// a line as an item of a list.
#let address-lines(value) = {
  if type(value) == str { return value.trim().split("\n").join(linebreak()) }
  if type(value) != content { return value }
  if value.func() == enum.item and value.has("number") {
    return [#value.number. #address-lines(value.body)]
  }
  if value.func() == sequence { return value.children.map(address-lines).join() }
  value
}
