#import "style.typ": gap, heading-size, link-line, paragraph-step, part-step, table-line, text-size

#let letter-text(link-underline: none, body) = {
  set par(justify: true)
  show selector.or(title, heading): set par(justify: false)

  show title: set text(size: text-size)
  show title: set block(below: gap(part-step))
  show heading: set text(size: heading-size)
  show heading: set block(above: gap(part-step), below: gap(paragraph-step))

  show quote.where(block: true): set block(spacing: gap(paragraph-step))
  set table(stroke: table-line)
  show link: underline.with(..link-line(link-underline))
  body
}
