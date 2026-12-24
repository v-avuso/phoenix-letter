#!/usr/bin/env python3
"""Draw example.typ as example.svg, the picture in the README. Needs typst and mutool.

The words stay text. Typst's own SVG draws every letter as an outline: far larger, and
nobody can read in a diff what changed. Each run of words gets its place and width from the PDF,
so the picture also keeps its lines where Liberation Sans, Arial and Helvetica are missing.
"""
from pathlib import Path
import subprocess
import tempfile
import xml.etree.ElementTree as ET
from xml.sax.saxutils import escape

DOCS = Path(__file__).resolve().parent


def number(value):
    return f'{float(value):.2f}'.rstrip('0').rstrip('.')


def runs(characters, size):
    """Words with an ordinary space between them stay together; justified lines are split."""
    start, text, end = None, '', 0
    for character in characters:
        x, symbol = float(character.get('x')), character.get('c')
        if start is not None and text.endswith(' ') and abs(x - end - 0.278 * size) > 0.02:
            yield start, text.rstrip(), end
            start, text = None, ''
        if start is None:
            start = x
        text += symbol
        if symbol != ' ':
            end = float(character.get('quad').split()[2])
    yield start, text.rstrip(), end


def lines(page):
    for line in page.iter('line'):
        for font in line.iter('font'):
            characters, size = font.findall('char'), float(font.get('size'))
            weight = ' font-weight="bold"' if 'Bold' in font.get('name') else ''
            yield (f'<g font-size="{number(size)}"{weight} fill="{characters[0].get("color")}">' + ''.join(
                f'<text x="{number(start)}" y="{number(characters[0].get("y"))}" textLength="{number(end - start)}" '
                f'lengthAdjust="spacingAndGlyphs">{escape(text)}</text>'
                for start, text, end in runs(characters, size)) + '</g>')


def strokes(trace):
    for path in trace.iter('stroke_path'):
        *_, left, top = map(float, path.get('transform').split())
        start, end = path.find('moveto'), path.find('lineto')
        levels = [float(value) for value in path.get('color').split()]
        colour = '#' + ''.join(f'{round(value * 255):02x}' for value in (levels * 3)[:3])
        dash = f' stroke-dasharray="{path.get("dash")}" stroke-linecap="round"' if path.get('dash') else ''
        yield (f'<path d="M{number(left + float(start.get("x")))} {number(top + float(start.get("y")))}'
               f'L{number(left + float(end.get("x")))} {number(top + float(end.get("y")))}" '
               f'stroke="{colour}" stroke-width="{path.get("linewidth")}"{dash}/>')


def main():
    with tempfile.TemporaryDirectory() as folder:
        pdf = Path(folder) / 'example.pdf'
        subprocess.run(['typst', 'compile', DOCS / 'example.typ', pdf], check=True)

        def draw(kind):
            return ET.fromstring(subprocess.run(['mutool', 'draw', '-q', '-F', kind, pdf], check=True,
                                                capture_output=True).stdout)
        page, trace = draw('stext').find('page'), draw('trace')
    width, height = number(page.get('width')), number(page.get('height'))
    (DOCS / 'example.svg').write_text('\n'.join([
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" '
        'font-family="\'Liberation Sans\', Arial, Helvetica, sans-serif">',
        '<rect width="100%" height="100%" fill="#fff"/>',
        *strokes(trace), *lines(page), '</svg>', '']))


if __name__ == '__main__':
    main()
