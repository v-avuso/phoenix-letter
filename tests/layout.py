"""Check observable layout in the synthetic Omd2Typst letter, using Poppler."""
import re
import subprocess
import sys
import xml.etree.ElementTree as ET

pdf = sys.argv[1]
root = ET.fromstring(subprocess.check_output(['pdftotext', '-bbox-layout', pdf, '-']))
ns = {'x': 'http://www.w3.org/1999/xhtml'}
pages = []
for page in root.findall('.//x:page', ns):
    pages.append([(' '.join(w.text or '' for w in line), line.attrib)
                  for line in page.findall('.//x:line', ns)])


def find(needle, lines):
    return next((text, box) for text, box in lines if needle in text)


# A return-address occurrence alone must not mask a missing top-right header.
header = [(text, box) for text, box in pages[0]
          if float(box['yMin']) < 45 * 72 / 25.4 and float(box['xMin']) > 120 * 72 / 25.4]
for expected in ('Erika Beispiel', 'Musterstraße 12', '12345 Musterstadt', 'erika@example.invalid'):
    assert any(expected in text for text, _ in header), f'Missing sender header: {expected}'

# Recipient belongs to the DIN B window and numbered address lines are not lists.
mm = 72 / 25.4
window = [(text, box) for text, box in pages[0]
          if 45 * mm <= float(box['yMin']) <= 90 * mm and float(box['xMin']) < 105 * mm]
address = [next(box for text, box in window if text.startswith(s))
           for s in ('Stadtverwaltung', '29. Abteilung', 'Rathausstraße', '12345 Musterstadt')]
assert all(20 * mm <= float(b['xMin']) < float(b['xMax']) <= 105 * mm for b in address)
assert 62 * mm <= float(address[0]['yMin']) and float(address[-1]['yMax']) <= 90 * mm
steps = [float(b['yMin']) - float(a['yMin']) for a, b in zip(address, address[1:])]
assert max(steps) - min(steps) < 0.2, 'Numbered department line introduced list spacing'
return_line = next(box for text, box in window if text.startswith('Erika Beispiel ·'))
assert 45 * mm <= float(return_line['yMin']) < 50 * mm, 'Return line must occupy the top 5mm row'
reference = find('Aktenzeichen', pages[0])[1]
assert float(reference['xMin']) >= 120 * mm and float(reference['yMin']) < 65 * mm
date_label = find('Datum', pages[0])[1]
# Everything administrative shares one step: six lines fill the 27.3mm address zone.
small = 27.3 / 6 * mm
assert abs(steps[0] - small) < 0.2
assert abs(float(date_label['yMin']) - float(reference['yMin']) - small) < 0.2
for value in ('PG 00 123/26', '19.10.2026', '12345 Musterstadt'):
    assert abs(float(next(box for text, box in pages[0] if text.endswith(value))['xMax']) - 190 * mm) < 0.5

# The text follows one rhythm: 5mm lines, 7.5mm paragraphs, 10mm before and after a new part.
line, paragraph, part = 5 * mm, 7.5 * mm, 10 * mm
subject = find('Stellungnahme zur neuen', pages[0])[1]
assert 98.4 * mm < float(subject['yMin']) < 101 * mm, 'The text field begins at 98.46mm'
greeting = find('Sehr geehrte', pages[0])[1]
opening = find('hiermit übersende', pages[0])[1]
assert abs(float(greeting['yMin']) - float(subject['yMin']) - part) < 0.2
assert abs(float(opening['yMin']) - float(greeting['yMin']) - paragraph) < 0.2

# Baselines count. Poppler reports boxes, and those of 12.5pt headings start 1.820pt higher.
ascent = 1.82
heading_index = next(i for i, (text, _) in enumerate(pages[0]) if text == 'Ausgangslage')
heading_box = pages[0][heading_index][1]
first_line = pages[0][heading_index + 1][1]
second_line = pages[0][heading_index + 2][1]
assert abs(float(second_line['yMin']) - float(first_line['yMin']) - line) < 0.2
assert abs(float(first_line['yMin']) - float(heading_box['yMin']) - paragraph - ascent) < 0.2
before = pages[0][heading_index - 1][1]
assert abs(float(heading_box['yMin']) - float(before['yMin']) - part + ascent) < 0.2

section = next(i for i, (text, _) in enumerate(pages[0]) if text == 'Prüfung 1')
next_section = next((i for i, (text, _) in enumerate(pages[0]) if text == 'Prüfung 2'), len(pages[0]))
starts = [i for i in range(section + 1, next_section)
          if pages[0][i][0].startswith('Die Landschaftsgestaltungs')]
assert len(starts) >= 2, 'Fixture must exercise a paragraph boundary'
for i in starts[1:]:
    assert abs(float(pages[0][i][1]['yMin']) - float(pages[0][i - 1][1]['yMin']) - paragraph) < 0.2

# The conventional closing and plain sender-name signature stay together.
last = pages[-1]
closing_index = next(i for i, (text, _) in enumerate(last) if text == 'Mit freundlichen Grüßen')
closing = last[closing_index][1]
assert abs(float(closing['yMin']) - float(last[closing_index - 1][1]['yMin']) - part) < 0.2
signature = find('Erika Beispiel', last)[1]
assert abs((float(signature['yMin']) - float(closing['yMin'])) / mm - 20) < 0.1
fonts = subprocess.check_output(['pdffonts', pdf], text=True)
assert 'LiberationSans' in fonts and 'LiberationSans-Bold' in fonts
assert all('yes' in row for row in fonts.splitlines()[2:] if row.strip())
print('PASS: top return row, window bounds, compact department line, reference/heading/line spacing, signing space, embedded Liberation Sans')

# Inspect actual vector strokes: long return rule, clear gap, first-sheet marks.
def strokes(page):
    svg = ET.fromstring(subprocess.check_output([
        'pdftocairo', '-svg', '-f', str(page), '-l', str(page), pdf, '-']))
    result = []
    for element in svg.iter():
        if element.attrib.get('stroke-width') != '0.25':
            continue
        points = [float(n) for n in re.findall(r'-?\d+(?:\.\d+)?(?:e[+-]?\d+)?', element.attrib['d'])]
        matrix = [float(n) for n in re.findall(r'-?\d+(?:\.\d+)?', element.attrib['transform'])]
        a, b, c, d, e, f = matrix
        x1, y1, x2, y2 = points
        result.append((a*x1+c*y1+e, b*x1+d*y1+f, a*x2+c*y2+e, b*x2+d*y2+f))
    return result

first = strokes(1)
rule = next(line for line in first if abs(line[0] - 25*mm) < 0.5)
assert abs((rule[2] - rule[0])/mm - 80) < 0.2
assert rule[1] - float(return_line['yMax']) >= 1.2*mm
marks = [line for line in first if abs(line[0]) < 0.1]
assert len(marks) == 3
for line, (position, length) in zip(sorted(marks, key=lambda line: line[1]), ((105, 5), (148.5, 7.5), (210, 5))):
    assert abs(line[1]/mm - position) < 0.2 and abs(line[2]/mm - length) < 0.2
assert abs(rule[1]/mm - 50) < 0.1, 'The rule closes the 5mm return row'
for page in pages[1:]:
    assert 25 * mm <= float(page[0][1]['yMin']) < 27 * mm, 'Later pages begin at 25mm'
for page in pages:
    number = page[-1]
    assert number[0].startswith('Seite ') and abs(float(number[1]['xMax']) - 190 * mm) < 0.5
    assert float(page[-2][1]['yMax']) < 272.5 * mm < 277 * mm < float(number[1]['yMin']) < 281 * mm
for page in range(2, len(pages)+1):
    assert not strokes(page), 'Handling marks belong only to the first sheet'
assert any('19.10.2026' in text for text, _ in pages[0])
print('PASS: numeric date, 80mm return rule/clearance, 0.25pt edge marks on first page only')
