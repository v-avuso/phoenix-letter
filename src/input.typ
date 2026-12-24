#import "content.typ": is-blank

#let demand(condition, message) = assert(condition, message: "Phoenix letter: " + message)

/// Names everything that is wrong at once.
#let check-input(sender, recipient, signature) = {
  let is-given(key) = {
    let value = sender.at(key, default: none)
    type(value) == str and not is-blank(value)
  }
  let problems = (
    if not is-given("name") {
      "sender_name fehlt oder ist kein reiner Text. Namen des Absenders ergänzen."
    },
    if not is-given("address") {
      "sender_address fehlt oder ist kein reiner Text. Anschrift ergänzen, etwa: Weg 1, 12345 Ort."
    },
    if is-blank(recipient) {
      "recipient fehlt. Empfänger ergänzen, eine Adresszeile pro Zeile."
    },
    if type(signature) not in (type(none), str) {
      "signature ist kein reiner Text. Namen ohne Formatierung schreiben oder weglassen."
    },
  ).filter(problem => problem != none)
  demand(problems.len() == 0, problems.join(" "))
}

/// Needs a context: only the layout shows how much room something takes.
#let check-fit(body, area, message) = {
  let rounding = 0.01pt
  let size = measure(body, width: area.width)
  demand(size.width <= area.width + rounding and size.height <= area.height + rounding, message)
}
