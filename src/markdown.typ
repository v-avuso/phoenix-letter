// The Markdown of a letter: paragraphs, headings, lists, bold, italics, links and line breaks. All else stops with a
// message, because half-read signs in a finished letter would be worse than no letter.
#import "input.typ": demand

// A sign after a backslash is no Markdown. It waits as a character that no text uses, until the text is set.
#let hidden = 0xF0000
#let hide(line) = line.replace(regex("\\\\([!-/:-@\\[-`{-~])"), it => str.from-unicode(hidden + it.captures.first().to-unicode()))
#let shown(text) = text.replace(regex("[\u{F0021}-\u{F007E}]"), it => str.from-unicode(it.text.to-unicode() - hidden))

#let unknown = (
  (regex("^\\s*\\|"), "Eine Tabelle"),
  (regex("^\\s*(```|~~~)"), "Ein Block mit Code"),
  (regex("`"), "Code"),
  (regex("^\\s*>"), "Ein Zitatblock"),
  (regex("!\\[|!?\\[\\["), "Ein Bild oder Obsidian-Link"),
  (regex("\\[\\^"), "Eine Fußnote"),
  (regex("<(!--|/?[a-zA-Z][a-zA-Z0-9]*[\\s/>])|%%"), "HTML oder ein Kommentar"),
  (regex("^\\s*([|:]?\\s*-{3,}[\\s|:-]*|(\\*\\s*){3,}|(_\\s*){3,}|={3,})$"), "Eine Trennlinie"),
)

#let check(line) = {
  for (sign, name) in unknown {
    demand(sign not in line, name + " geht im Brief nicht, nur Absätze, Überschriften, Listen, **fett**, *kursiv* und Links: " + shown(line).trim())
  }
}

#let word = regex("[\\p{L}\\p{N}]")
#let marks = (
  // Three stars are both. Stars and underscores inside a word belong to it, as in "Nachbar*innen" and "mein_name".
  (regex("\\*\\*\\*([^\\s*](?:[^*]*[^\\s*])?)\\*\\*\\*"), true, (inner, _) => strong(emph(inner))),
  (regex("\\*\\*([^\\s*]|[^\\s*](?:[^*]|\\*[^*]+\\*)*[^\\s]|\\*[^*]+\\*(?:[^*]|\\*[^*]+\\*)*[^\\s*])\\*\\*"), false, (inner, _) => strong(inner)),
  (regex("__([^\\s_](?:[^_]*[^\\s_])?)__"), true, (inner, _) => strong(inner)),
  (regex("\\*([^\\s*]|(?:[^\\s*]|\\*\\*[^*]+\\*\\*)(?:[^*]|\\*\\*[^*]+\\*\\*)*(?:[^\\s*]|\\*\\*[^*]+\\*\\*))\\*"), true, (inner, _) => emph(inner)),
  (regex("_([^\\s_](?:[^_]*[^\\s_])?)_"), true, (inner, _) => emph(inner)),
  (regex("\\[([^\\[\\]]+)\\]\\(\\s*<?([^\\s()<>]*(?:\\([^\\s()]*\\)[^\\s()<>]*)*)>?\\s*\\)"), false, (inner, target) => link(shown(target), inner)),
  (regex("<((?:https?://|mailto:)[^\\s<>]+)>"), false, (inner, _) => link(shown(inner.text), inner)),
  (regex("<([^\\s<>@]+@[^\\s<>@]+)>"), false, (inner, _) => link("mailto:" + shown(inner.text), inner)),
  (regex("\\n"), false, (_, _) => linebreak()),
)

#let last-sign(text) = if text == "" { "" } else { text.clusters().last() }

/// The words of one paragraph.
#let inline(source) = {
  let rest = source
  let before = ""
  let plain = ""
  let result = ()
  while rest != "" {
    let first = none
    for (sign, apart, make) in marks {
      let found = rest.match(sign)
      if found == none or (first != none and first.found.start <= found.start) { continue }
      first = (found: found, apart: apart, make: make)
    }
    if first == none { plain += rest; break }
    let (found, apart, make) = first
    let left = last-sign(before + rest.slice(0, found.start))
    let right = rest.slice(found.end)
    if apart and (word in left or right.starts-with(word)) {
      // The sign belongs to a word: go on behind it.
      let end = found.start + 1
      plain += rest.slice(0, end)
      before = rest.slice(0, end)
      rest = rest.slice(end)
      continue
    }
    plain += rest.slice(0, found.start)
    if plain != "" { result.push([#shown(plain)]) }
    plain = ""
    let inner = found.captures.at(0, default: none)
    let is-address = found.text.starts-with("<")
    let inner = if inner == none { none } else if is-address { text(shown(inner)) } else { inline(inner) }
    result.push(make(inner, found.captures.at(1, default: none)))
    before = found.text
    rest = right
  }
  if plain != "" { result.push([#shown(plain)]) }
  result.join()
}

#let bullet = regex("^( *)([-*+]|[0-9]{1,9}[.)])( +)(\\S.*)$")
#let number(mark) = if mark.len() > 1 { int(mark.slice(0, -1)) }

/// Reads lines without the signs that `check` refuses.
#let blocks(lines, in-item: false) = {
  let result = ()
  let paragraph = ()
  let at = 0
  let flush(paragraph) = if paragraph == () { () } else {
    let last = paragraph.len() - 1
    // Two spaces or a backslash at the end of a line begin a new one. All other ends are only a space.
    let joined = for (i, line) in paragraph.enumerate() {
      let end = line.match(regex("(  +|\\\\)$"))
      if i == last { line.trim() } else if end != none { line.slice(0, end.start).trim() + "\n" } else { line.trim() + " " }
    }
    // The first words of an item stand beside its sign, without a gap to a list below.
    if in-item { ((words: inline(joined)),) } else { ([#parbreak()#inline(joined)#parbreak()],) }
  }
  while at < lines.len() {
    let line = lines.at(at)
    let title = line.match(regex("^ {0,3}(#{1,6})\\s+(.+?)\\s*#*\\s*$"))
    let item = line.match(bullet)
    // A date at the start of a line inside a paragraph is no list.
    if item != none and paragraph != () and number(item.captures.at(1)) not in (none, 1) { item = none }
    if line.trim() == "" {
      result += flush(paragraph)
      paragraph = ()
      at += 1
    } else if title != none {
      result += flush(paragraph)
      paragraph = ()
      result.push(heading(depth: title.captures.first().len(), inline(title.captures.last())))
      at += 1
    } else if item != none {
      result += flush(paragraph)
      paragraph = ()
      let kind = last-sign(item.captures.at(1))
      let first = number(item.captures.at(1))
      let indent = item.captures.first().len()
      let items = ()
      let loose = false
      while at < lines.len() {
        let next = lines.at(at).match(bullet)
        if next == none or next.captures.first().len() > indent + 1 or last-sign(next.captures.at(1)) != kind { break }
        let inside = next.captures.slice(0, 3).map(part => part.len()).sum()
        let own = (next.captures.last(),)
        at += 1
        // What is indented belongs to the item, and so does the next line of its text. An empty line only if the list goes on.
        while at < lines.len() {
          let line = lines.at(at)
          let depth = line.len() - line.trim(" ", at: start).len()
          if line.trim() == "" {
            let after = lines.slice(at).find(line => line.trim() != "")
            if after == none { break }
            let deeper = after.len() - after.trim(" ", at: start).len() > indent + 1
            if not deeper { break }
            own.push("")
          } else if depth > indent + 1 {
            own.push(line.slice(calc.min(depth, inside)))
          } else if line.match(bullet) == none and own.last() != "" and not line.starts-with("#") {
            own.push(line)
          } else { break }
          at += 1
        }
        items.push(blocks(own, in-item: true))
        let empty = at
        while at < lines.len() and lines.at(at).trim() == "" { at += 1 }
        let goes-on = at < lines.len() and lines.at(at).match(bullet) != none
        if empty < at and goes-on { loose = true }
        if not goes-on { break }
      }
      result.push(if first == none { list(tight: not loose, ..items) } else { enum(start: first, tight: not loose, ..items) })
    } else {
      paragraph.push(line)
      at += 1
    }
  }
  result += flush(paragraph)
  if not in-item { return result.join() }
  for (i, part) in result.enumerate() {
    if type(part) != dictionary { part } else {
      if i > 0 { parbreak() }
      part.words
    }
  }
}

#let markdown(source) = {
  let lines = source.replace("\r\n", "\n").replace("\t", "    ").split("\n").map(hide)
  for line in lines { check(line) }
  blocks(lines)
}
