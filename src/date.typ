#let months = (
  "januar", "februar", "märz", "april", "mai", "juni",
  "juli", "august", "september", "oktober", "november", "dezember",
)

#let day = "(0?[1-9]|[12][0-9]|3[01])"
#let month = "(0?[1-9]|1[0-2])"
#let year = "([0-9]{4})"
#let iso-date = regex("^" + year + "-" + month + "-" + day + "$")
#let german-date = regex("^" + day + "\\." + month + "\\." + year + "$")
#let written-date = regex("(?i)^" + day + "\\. (" + months.join("|") + ") " + year + "$")

#let format(day, month, year) = {
  let two-digits(number) = if number.len() < 2 { "0" + number } else { number }
  (two-digits(day), two-digits(month), year).join(".")
}

/// Shows a date as DD.MM.YYYY. A value that is no date comes back unchanged.
#let numeric-date(value) = {
  if type(value) == datetime { return value.display("[day].[month].[year]") }
  if type(value) != str { return value }
  value
    .replace(iso-date, found => format(..found.captures.rev()))
    .replace(german-date, found => format(..found.captures))
    .replace(written-date, found => {
      let (day, name, year) = found.captures
      format(day, str(months.position(month => month == lower(name)) + 1), year)
    })
}
