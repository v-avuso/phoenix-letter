#import "din5008.typ": page-number-area, recipient-area, recipient-lines, return-area

#let font = "Liberation Sans"

#let text-size = 10pt
#let heading-size = 12.5pt
#let information-size = 9pt
#let return-size = 8pt
#let page-number-size = 9pt

#let text-color = rgb("#1a1a1a")
#let secondary-color = rgb("#666666")
#let page-number-color = rgb("#767676") // lightest grey with a contrast of 4.5:1 on white

#let fine-line = 0.25pt + black
#let table-line = 0.5pt + secondary-color
#let return-rule-gap = 1.2mm
#let label-gap = 5mm

#let link-line(dash) = (
  stroke: (paint: text-color, thickness: 0.6pt, cap: "round", dash: dash),
  offset: 1.8pt,
)

// All distances are from baseline to baseline.
#let line-step = 5mm
#let paragraph-step = 7.5mm
#let part-step = 10mm
#let signature-step = 20mm
#let enclosures-step = 10mm
#let administrative-step = recipient-area.height / recipient-lines
#let return-step = return-area.height - return-rule-gap
#let page-number-step = page-number-area.height

// Every line is a box as high as its step, whatever its font size. So the space between two
// blocks is their distance less one line.
#let above-baseline = 75%
#let lines(step, body) = {
  set text(top-edge: above-baseline * step, bottom-edge: (above-baseline - 100%) * step)
  set par(leading: 0pt)
  body
}
#let gap(step) = step - line-step

#let base(body) = {
  set text(font: font, size: text-size, fill: text-color)
  set par(spacing: gap(paragraph-step))
  lines(line-step, body)
}
