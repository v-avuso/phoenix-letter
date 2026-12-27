# All options

```typst
#import "@local/phoenix-letter:0.1.0": phoenix-letter
#show: phoenix-letter.with(
  sender: (name: "Erika Beispiel", address: "Musterstraße 12, 12345 Musterstadt", extra: "erika@example.org"),
  recipient: [Stadtverwaltung Musterstadt\ Rathausstraße 1\ 12345 Musterstadt],
  subject: "Danke für den neuen Stadtpark",
  date: "19.10.2026",
)
```

| Option | Meaning |
| --- | --- |
| `sender` | `name` and `address` are required. A comma and a space in the address begin a new line. `extra` is optional, for example for phone or e-mail. |
| `recipient` | Required, at most six lines. |
| `subject` | Optional. Also the title of the PDF, which screen readers need. |
| `date` | Optional. `2026-10-19`, `19.10.2026` and `19. Oktober 2026` all become `19.10.2026`. Other text stays as it is. |
| `reference` | Optional, shown as "Aktenzeichen". |
| `language` | `"de"` unless you say otherwise. Sets hyphenation. The fixed words stay German. |
| `signature` | Another name below the closing. A single space (`" "`) leaves the name out. |
| `enclosures` | Optional, one per line. Stands below the name as "Anlage" or "Anlagen". |
| `link-underline` | `"dotted"` or `"solid"`. |

Greeting and closing are normal paragraphs that you write yourself. The template knows usual closings such as "Mit
freundlichen Grüßen" and "Viele Grüße", and adds the name with room to sign.

## Accessible PDF

```sh
typst compile --pdf-standard ua-1 letter.typ letter.pdf
```

This needs a subject, and headings that begin at the first level and skip none. It checks what a program can check. Whether a
letter is pleasant to listen to, only a person can tell.
