#import "din5008.typ": page-number-area, sheet-height, sheet-width, text-field
#import "style.typ": lines, page-number-color, page-number-size, page-number-step

#let margin = (
  left: text-field.left,
  right: sheet-width - text-field.right,
  top: text-field.later-top,
  bottom: sheet-height - text-field.bottom,
)

/// Places something at a point of the sheet, measured from its top left corner.
#let at(x, y, body) = place(top + left, dx: x - margin.left, dy: y - margin.top, body)

#let page-number = context {
  let (total,) = counter(page).final()
  if total > 1 {
    show: lines.with(page-number-step)
    set text(size: page-number-size, fill: page-number-color)
    align(right)[Seite #counter(page).display() von #total]
  }
}

#let sheet(body) = {
  set page(
    width: sheet-width,
    height: sheet-height,
    margin: margin,
    footer: page-number,
    footer-descent: page-number-area.top - text-field.bottom,
  )
  body
}
