#import "@local/phoenix-letter:0.1.0": letter-from-note

// Omd2Typst reads the keys of this literal dictionary for its language picker.
#let _lang_strings = (
  "de": none,
  "en": none,
)

#let template(fm: (:), doc) = letter-from-note(fm, doc)

#let callout(kind, title, body) = [#strong(title) #linebreak() #body]
