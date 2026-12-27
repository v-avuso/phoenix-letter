#import "src/body.typ": letter-text
#import "src/closing.typ": enclosed, signed
#import "src/content.typ": address-lines, or-none
#import "src/date.typ": numeric-date
#import "src/input.typ": check-input
#import "src/first-page.typ": first-page
#import "src/page.typ": sheet
#import "src/style.typ": base

#let phoenix-letter(
  sender: (:),
  recipient: none,
  subject: none,
  date: none,
  reference: none,
  language: "de",
  signature: none,
  enclosures: none,
  link-underline: "dotted",
  body,
) = {
  check-input(sender, recipient, signature)

  set document(title: or-none(subject), author: sender.name)
  set text(lang: language)
  show: base
  show: sheet

  first-page(
    sender-name: sender.name,
    sender-address: sender.address.split(", "),
    sender-extra: or-none(address-lines(sender.at("extra", default: none))),
    recipient: address-lines(recipient),
    information: (
      Aktenzeichen: or-none(reference),
      Datum: or-none(numeric-date(date)),
    ),
  )

  show: letter-text.with(link-underline: link-underline)
  if or-none(subject) != none { title() }
  signed(body, sender-name: sender.name, signature: signature)
  enclosed(or-none(address-lines(enclosures)))
}

/// A letter from the flat fields of a Markdown file, for whatever reads one: the command and the adapter for Omd2Typst.
/// Only these fields reach the letter. A note can hold private ones.
#let letter-from-note(fields, doc) = {
  let field(key, default: none) = fields.at(key, default: default)

  phoenix-letter(
    sender: (
      name: field("sender_name"),
      address: field("sender_address"),
      extra: field("sender_extra"),
    ),
    recipient: field("recipient"),
    subject: field("subject"),
    date: field("date"),
    reference: field("reference"),
    signature: field("signature"),
    enclosures: field("enclosures"),
    language: field("language", default: "de"),
    context {
      // Notes often begin with ##. The highest heading in use becomes the first level.
      let deepest = 6
      let top = calc.min(deepest, ..query(heading).map(it => it.depth))
      show: doc => range(deepest).fold(doc, (doc, i) => {
        show heading.where(depth: top + i): set heading(level: 1 + i)
        doc
      })
      doc
    },
  )
}
