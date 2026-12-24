"""What a letter does with its content: refused letters, closings, page numbers, long addresses."""
from pathlib import Path
import subprocess
import tempfile
import xml.etree.ElementTree as ET

MM = 72/25.4
VALID = {
    'sender': '(name: "Erika Beispiel", address: "Musterstraße 12, 12345 Musterstadt")',
    'recipient': r'[Stadtverwaltung Musterstadt\ Rathausstraße 1\ 12345 Musterstadt]',
    'subject': '"Danke für den neuen Stadtpark"',
}


def compile_letter(folder, body='Sehr geehrte Damen und Herren,\n\nvielen Dank.\n', **changes):
    fields = {key: value for key, value in {**VALID, **changes}.items() if value is not None}
    source, pdf = Path(folder)/'letter.typ', Path(folder)/'letter.pdf'
    source.write_text('#import "@local/phoenix-letter:0.1.0": phoenix-letter\n#show: phoenix-letter.with('
                      + ', '.join(f'{key}: {value}' for key, value in fields.items()) + ')\n' + body)
    pdf.unlink(missing_ok=True)
    return subprocess.run(['typst', 'compile', str(source), str(pdf)], capture_output=True, text=True), pdf


def lines(pdf):
    root = ET.fromstring(subprocess.check_output(['pdftotext', '-bbox-layout', str(pdf), '-']))
    ns = {'x': 'http://www.w3.org/1999/xhtml'}
    return [[(' '.join(w.text or '' for w in line), {k: float(v)/MM for k, v in line.attrib.items()})
             for line in page.findall('.//x:line', ns)] for page in root.findall('.//x:page', ns)]


def rows(count):
    return '[' + r'\ '.join(f'Zeile {i + 1}' for i in range(count)) + ']'


with tempfile.TemporaryDirectory(prefix='phoenix-content-') as folder:
    # Better no letter than a wrong one, and the message names the field.
    refused = {
        'sender_name': dict(sender='(address: "Musterstraße 12, 12345 Musterstadt")'),
        'sender_address': dict(sender='(name: "Erika Beispiel", address: " ")'),
        'recipient': dict(recipient=None),
        'recipient ': dict(recipient='"  "'),
        'signature': dict(signature='[Erika]'),
        'Rücksendeadresse ist zu lang': dict(sender=f'(name: "Erika Beispiel", address: "{"Sehr lange Straße " * 8}1, 12345 Musterstadt")'),
        'Empfänger ist zu lang': dict(recipient=rows(7)),
        # Too wide for the window: it wraps, and then has too many lines.
        'Empfänger ist zu lang ': dict(recipient='[' + 'Bundesministerium für Beispiele ' * 14 + ']'),
        'Absender ist zu lang': dict(sender='(name: "Erika Beispiel", address: "Weg 1, 12345 Ort", extra: ' + rows(9) + ')'),
    }
    for reason, change in refused.items():
        result, pdf = compile_letter(folder, **change)
        assert result.returncode and 'Phoenix letter: ' in result.stderr and reason.strip() in result.stderr, (reason, result.stderr)

    # Six recipient lines fit the address zone completely.
    result, pdf = compile_letter(folder, recipient=rows(6))
    assert not result.returncode, result.stderr
    address = [box for text, box in lines(pdf)[0] if text.startswith('Zeile')]
    assert len(address) == 6 and address[0]['yMin'] >= 62.7 and address[-1]['yMax'] <= 90
    assert all(20 <= box['xMin'] and box['xMax'] <= 105 for box in address)

    # One page needs no number.
    assert not any('Seite' in text for text, _ in lines(pdf)[0])

    # A name typed below the closing is not repeated; a mention in the text stays.
    for closing in ('Mit freundlichen Grüßen', 'Viele Grüße', 'Mit freundlichen Grüßen,'):
        for typed in ('', '\nErika Beispiel\n'):
            result, pdf = compile_letter(folder, f'Hallo,\n\nhier schreibt Erika Beispiel.\n\n{closing}\n{typed}')
            assert not result.returncode, result.stderr
            page = lines(pdf)[0]
            at = next(i for i, (text, _) in enumerate(page) if text == closing)
            assert abs(page[at][1]['yMin'] - page[at - 1][1]['yMin'] - 10) < 0.1, closing
            assert [text for text, _ in page[at + 1:]] == ['Erika Beispiel'], page[at + 1:]
            assert abs(page[at + 1][1]['yMin'] - page[at][1]['yMin'] - 20) < 0.1
            assert page[at - 1][0] == 'hier schreibt Erika Beispiel.'

    # Closing and name never part at the end of a page.
    for filler in range(20, 45):
        result, pdf = compile_letter(folder, 'Absatz.\n\n' * filler + 'Mit freundlichen Grüßen\n')
        pages = [[text for text, _ in page] for page in lines(pdf)]
        closing = next(page for page in pages if 'Mit freundlichen Grüßen' in page)
        assert closing[closing.index('Mit freundlichen Grüßen') + 1] == 'Erika Beispiel', filler
        assert sum(page.count('Erika Beispiel') for page in pages) == 2, 'sender and closing name'

    # A long subject wraps and pushes the text down. No subject leaves no gap.
    result, pdf = compile_letter(folder, subject='"' + 'Sehr langer Betreff zum Stadtpark ' * 6 + '"')
    page = lines(pdf)[0]
    subject = [box for text, box in page if 'Betreff' in text]
    greeting = next(box for text, box in page if text.startswith('Sehr geehrte'))
    assert len(subject) > 1 and abs(greeting['yMin'] - subject[-1]['yMin'] - 10) < 0.1
    result, pdf = compile_letter(folder, subject=None)
    assert not result.returncode, result.stderr
    greeting = next(box for text, box in lines(pdf)[0] if text.startswith('Sehr geehrte'))
    assert 98.4 < greeting['yMin'] < 101
print('PASS: refused letters, address limits, closings, page numbers, long and missing subject')
