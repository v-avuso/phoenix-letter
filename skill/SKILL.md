---
name: phoenix-letter
description: Write a formal German letter and make a print-ready PDF for the window envelope (DIN 5008) with the command phoenix-letter, from Markdown with a few fields on top. Use when a letter to an authority, company, landlord, insurance or person should be drafted, answered, corrected or turned into a PDF, such as an objection, a cancellation, a request or a cover letter for documents.
---

# Write a letter with Phoenix Letter

One Markdown file in, one PDF out. The layout is done: never build a letter with HTML, LaTeX or Word instead, and don't
rebuild address, date or page numbers in the text.

## Steps

1. **Get the facts.** Recipient with full address, reference of the other side (Aktenzeichen, Kundennummer), what the letter
   should achieve, deadlines. Read them from the letter that is being answered, if there is one. Ask once for all that is missing.
   Never invent a fact, an address, a reference or a paragraph of a law. Nobody there to answer? Word it so that it stays true without the missing
   fact, make the PDF anyway, and name the gap first in your report.
2. **Choose the folder.** Where the user keeps such documents, or asks for it. Letters are private: never into a Git
   repository, and none of their content into a commit, a memory or the web.
3. **Write `NAME.md`.** `phoenix-letter --example` prints one to start from. The name becomes the name of the PDF, so choose one that
   says who and what, such as `2026-10-19 Stadtverwaltung Hochbeet.md`, unless the folder has its own way.
4. **Look at the draft:** `phoenix-letter --preview NAME.md` prints the paths of pictures, one for each page. Open each one and check it
   against the list below. Correct the Markdown and repeat.
5. **Show the user the text** and name what they have to check: facts, tone, deadlines. For a legal effect, such as an objection, say what
   you verified and what not.
6. **Make the PDF** once the text is settled: `phoenix-letter NAME.md` prints its path. It never replaces a PDF: the next one is called
   `NAME-2.pdf`. So say which one counts, and leave deleting the older one to the user.

You don't send anything. The user prints, signs and posts it.

## The fields

Flat keys, exactly these names. Others are ignored without a word, so check in the picture that everything has arrived.

| Field | |
| --- | --- |
| `recipient` | Required. After a `\|`, one address line per line, at most six, without a blank line. Street and town come last, a floor or room above them. |
| `subject` | Required. What it is about, without the word "Betreff" and without a full stop. |
| `date` | Today, such as `19.10.2026`. Never added by itself. |
| `reference` | The file number of an authority or court, always shown as "Aktenzeichen". In quotation marks. A customer or member number belongs into the subject or the first sentence instead. |
| `enclosures` | What comes with the letter, after a `\|` one per line. Shown below the name as "Anlage" or "Anlagen". |
| `sender_name`, `sender_address`, `sender_extra` | Leave them out: the usual sender comes from the settings. Write them only for a letter by somebody else, and then name and address together. A comma and a space in the address begin a new line; `sender_extra` is for phone or e-mail. |
| `signature` | Only if another name than the sender's belongs below the closing. `" "` leaves it out. |
| `language` | `de`, or `en` for an English text. The fixed words stay German. |

A value with `: ` or ` #` in it, or one that is a number with a point, needs quotation marks.

**The command says that the sender is missing?** It has prepared a small file and names its path. Tell the user what is missing and where the
file lies, and open it for them if you can. Personal details don't have to pass through the chat. Until then you can still show the text.

## The text

- Greeting and closing are normal paragraphs: "Sehr geehrte Damen und Herren," and, in a paragraph of its own at the end, "Mit
  freundlichen Grüßen". After the greeting it goes on with a small letter, except for nouns and "Sie". **No name below:** it comes by itself, with room to sign.
- Short beats long, one page if possible. What you want stands in the first paragraph, reasons after it, what should happen until when at the end.
- Headings (`##`) only in a letter of several pages. Bold only for what must not be missed, such as a deadline.
- You answer a letter? Its date belongs into the first sentence, such as "auf Ihr Schreiben vom 05.10.2026".
- Copies of proofs, not the originals: say so in `enclosures`, such as "Rechnung (Kopie)", if the user agrees.
- Paragraphs, lists, bold, italics, headings and links work, all else is refused. Printed links show no address, so write an important one out.
- Quotation marks typed as `"` become the German ones.

## Check in the picture

- Recipient, date, reference, subject and all enclosures are there, spelled as in the source.
- The name stands exactly once below the closing.
- The sender on top is right for this letter, also when it came from the saved file.
- No placeholder is left, such as `[...]`, and no sign of Markdown.
- The last page holds more than the closing. Otherwise shorten the text.

More: `phoenix-letter --help`.
