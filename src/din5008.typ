// Form B of DIN 5008. Areas are measured from the top left corner of the sheet.

#let sheet-width = 210mm
#let sheet-height = 297mm

#let text-field = (
  left: 25mm,
  right: 190mm,
  first-top: 98.46mm,
  later-top: 25mm,
  bottom: 272mm,
)

#let area(left: text-field.left, right: text-field.right, top: 0mm, bottom: 0mm) = (
  left: left,
  top: top,
  width: right - left,
  height: bottom - top,
)

#let sender-area = area(top: 10mm, bottom: 40mm)

#let address-field = (right: 105mm, top: 45mm, bottom: 90mm)
#let return-area = area(
  right: address-field.right,
  top: address-field.top,
  bottom: address-field.top + 5mm,
)
#let recipient-area = area(
  right: address-field.right,
  top: address-field.top + 17.7mm,
  bottom: address-field.bottom,
)
#let recipient-lines = 6

#let information-area = area(left: 125mm, top: 50mm, bottom: address-field.bottom)
#let page-number-area = area(top: 277mm, bottom: 281mm)

#let marks = (
  (y: 105mm, length: 5mm), // fold
  (y: 148.5mm, length: 7.5mm), // punch hole
  (y: 210mm, length: 5mm), // fold
)
