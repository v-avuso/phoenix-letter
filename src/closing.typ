#import "content.typ": is-blank, plain-text
#import "style.typ": gap, part-step, signature-step

#let usual-closings = (
  "Mit freundlichen Grüßen",
  "Mit freundlichem Gruß",
  "Freundliche Grüße",
  "Viele Grüße",
  "Beste Grüße",
  "Herzliche Grüße",
  "Liebe Grüße",
  "Hochachtungsvoll",
)

/// Sets the closing apart and keeps it with the name below. That name always comes from here, so one
/// that the author typed is left out.
#let signed(body, sender-name: none, signature: none) = {
  show par: it => {
    let words = plain-text(it.body).trim()
    if words.trim(",", at: end) in usual-closings {
      block(above: gap(part-step), sticky: true, it)
    } else if words != sender-name {
      it
    }
  }
  body
  let name = if signature in (none, "") { sender-name } else { signature }
  if not is-blank(name) { block(above: gap(signature-step), name) }
}
