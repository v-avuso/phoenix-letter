#import "din5008.typ": (
  information-area, marks, recipient-area, recipient-lines, return-area, sender-area, text-field,
)
#import "input.typ": check-fit
#import "page.typ": at, margin
#import "style.typ": (
  administrative-step, fine-line, information-size, label-gap, lines, return-size,
  return-step, secondary-color,
)

#let in-area(area, body, step: administrative-step, position: top + left, too-long: none) = context {
  let body = lines(step, body)
  check-fit(body, area, too-long)
  at(area.left, area.top, block(width: area.width, height: area.height, align(position, body)))
}

#let stroke-at(x, y, length) = pdf.artifact(at(x, y, line(length: length, stroke: fine-line)))

#let first-page(sender-name: none, sender-address: (), sender-extra: none, recipient: none, information: (:)) = {
  for mark in marks { stroke-at(0mm, mark.y, mark.length) }

  in-area(
    sender-area,
    position: bottom + right,
    too-long: "Absender ist zu lang. Zeilen in der Anschrift oder in sender_extra kürzen.",
    (strong(sender-name), ..sender-address, sender-extra).filter(line => line != none).join(linebreak()),
  )

  in-area(
    return-area,
    step: return-step,
    too-long: "Rücksendeadresse ist zu lang. sender_name oder sender_address kürzen.",
    text(size: return-size, fill: secondary-color, (sender-name, ..sender-address).join(" · ")),
  )
  stroke-at(return-area.left, return-area.top + return-area.height, return-area.width)

  in-area(
    recipient-area,
    too-long: "Empfänger ist zu lang. Höchstens " + str(recipient-lines) + " Zeilen, zu breite Zeilen kürzen.",
    recipient,
  )

  let rows = information.pairs().filter(((label, value)) => value != none)
  if rows.len() > 0 {
    in-area(
      information-area,
      too-long: "Aktenzeichen oder Datum ist zu lang. Angabe kürzen.",
      text(size: information-size, grid(
        columns: (auto, 1fr),
        column-gutter: label-gap,
        align: (left, right),
        ..rows.map(((label, value)) => (text(fill: secondary-color, label), value)).flatten(),
      )),
    )
  }

  v(text-field.first-top - margin.top)
}
