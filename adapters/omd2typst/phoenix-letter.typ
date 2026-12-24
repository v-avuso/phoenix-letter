#import "@local/phoenix-letter:0.1.0": phoenix-letter

// Omd2Typst reads the keys of this literal dictionary for its language picker.
#let _lang_strings = (
  "de": none,
  "en": none,
)

#let template(fm: (:), doc) = {
  // Only these fields reach the letter. A note can hold private ones.
  let field(key, default: none) = fm.at(key, default: default)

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

#let callout(kind, title, body) = [#strong(title) #linebreak() #body]
