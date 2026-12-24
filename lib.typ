#import "src/body.typ": letter-text
#import "src/closing.typ": signed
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
}
