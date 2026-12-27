# Why Phoenix Letter looks the way it does

A quiet, formal letter that is easy to read and fits the window envelope. What was decided, and why, so that
later changes keep the reasons in mind. The values themselves live in `src/`.

## 📐 The page

The measures follow DIN 5008, form B, as shown in the
[public drawing](https://commons.wikimedia.org/wiki/File:DIN_5008_Form_B.svg). The standard itself costs money, and nobody
has certified this template.

| Decision | Reason |
| --- | --- |
| Return address in the top 5mm, then free space, recipient from 62.7mm | The free part belongs to the post, for example for its stamps. |
| At most six recipient lines | More would slip out of the window. The template refuses such a letter instead of printing it. |
| Return address is measured, not shrunk | Smaller text would be hard to read, and cut text would be wrong. |
| Reference and date on the right | Whoever sorts the letter finds them next to the address. |
| Fold and punch marks only on the first page | They help to fold and to file. Later pages stay clean. Many printers cut off the first millimetres of a mark. |
| Page number only with more than one page | A single page needs none. |

## 🎵 One rhythm

Every distance is a multiple of half a line, so the page looks calm without anybody placing anything:

| Distance between two lines of text | |
| --- | --- |
| In a paragraph | 5mm |
| Between paragraphs, and from a heading to its text | 7.5mm |
| Before a new part: after the subject, before a heading, before the closing | 10mm |
| Between closing and name | 20mm, room to sign |
| Between name and enclosures | 10mm |

A heading is closer to its own text than to the text before it, so the eye sees what belongs together. The address, sender
and information blocks have a tighter step of 4.55mm: six lines fill the recipient's zone.

## 🔤 Text

- **Liberation Sans** won over Source Sans 3, Open Sans, IBM Plex Sans and Geist, compared in real letters. The others were
  too compressed, or had numerals and capitals that stand out too much in a formal letter. That is taste, not science.
- **Justified and hyphenated.** Long German words would tear big gaps into justified lines without hyphenation.
- **Two greys** for what matters less: `#666666` for labels and the small return address, `#767676` for the page number. The
  second is the lightest neutral grey with a contrast of 4.5:1 on white, which
  [WCAG 1.4.3](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html) asks for.
- **Links have a dotted line, no blue.** They can be seen without colour and in print, and they don't compete with bold text.
- **Bold is for what the author stresses,** never for links.

## 🤝 What the template does for you, and what not

- Sender and recipient have to be there. A letter without them would look finished and be wrong.
- The name under the closing comes from the sender. Typed again, it is left out, so it never appears twice.
- No date is invented.
- Enclosures stand below the name. In the text they would land above it. "Anlage" or "Anlagen" follows from their number.
- At least two lines of a split paragraph stay together. Three would be nicer, but
  [Typst can't do that yet](https://github.com/typst/typst/issues/5931), and a workaround would break with the next text.

## 🧪 What the tests can't tell

They measure positions in the PDF and check it with veraPDF. They don't know your printer, your envelopes or your screen
reader. Print one letter before you send many.
