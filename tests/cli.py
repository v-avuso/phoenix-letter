"""The command phoenix-letter with made-up letters: what lands in the PDF, what it refuses, and that no file is ever replaced."""
import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys
import tempfile
import time

COMMAND = Path(sys.argv[1]).resolve()
HEAD = {
    'sender_name': 'Erika Beispiel',
    'sender_address': 'Musterstraße 12, 12345 Musterstadt',
    'recipient': '|\n  Stadtverwaltung Musterstadt\n  29. Abteilung\n  Rathausstraße 1\n  12345 Musterstadt',
    'subject': 'Danke für den Park',
}
# Signs that the reader doesn't know. Half-read they would stand in the letter.
REFUSED = ['| a | b |', 'a | b\n---|---', '```\ncode\n```', '`code`', '> Zitat', '![Haus](haus.png)', '![[haus.png]]', '[[Notiz]]',
           'Satz.[^1]', 'eins<br>zwei', '<!-- geheim -->', '%% geheim %%', 'Text\n\n---\n\nText', '***']
BODY = 'Sehr geehrte Damen und Herren,\n\nvielen Dank.\n\nMit freundlichen Grüßen\n'


def letter(body=BODY, **changes):
    fields = {key: value for key, value in {**HEAD, **changes}.items() if value is not None}
    return '---\n' + ''.join(f'{key}: {value}\n' for key, value in fields.items()) + '---\n' + body


def run(*arguments):
    return subprocess.run([str(COMMAND), *map(str, arguments)], capture_output=True, text=True)


def text(pdf):
    return subprocess.check_output(['pdftotext', '-layout', str(pdf), '-'], text=True)


with tempfile.TemporaryDirectory(prefix='phoenix-cli-') as directory:
    root = Path(directory)
    folder, settings = root/'Meine Briefe', root/'config'
    folder.mkdir()
    os.environ.update(XDG_CONFIG_HOME=str(settings), TMPDIR=str(root))

    def make(source, name='Brief an die Stadt.md'):
        for old in folder.iterdir():
            old.unlink()
        note = folder/name
        note.write_bytes(source.encode())
        result = run(note)
        assert note.read_bytes() == source.encode(), 'The letter itself was changed'
        return result, Path(result.stdout.strip())

    def made(source):
        result, pdf = make(source)
        assert not result.returncode and not result.stderr, result.stderr
        return text(pdf)

    # The example that everybody starts from.
    example = run('--example').stdout
    page = made(example)
    for expected in ('PG 00 123/26', '19.10.2026', 'Ein Vorschlag', 'Anlagen', 'Skizze des Hochbeets'):
        assert expected in page, expected
    assert page.rindex('Erika Beispiel') < page.index('Anlagen'), 'Enclosures belong below the name'

    # Signs that mean something to Typst stay what they are.
    page = made(letter('Hallo,\n\nerika@example.org zahlt 5 $ und #1 an "Otto" und „Anna“, wie geht\'s -- nach § 3 _nicht_ *mehr*.\n\nViele Grüße\n'))
    assert 'erika@example.org zahlt 5 $ und #1 an „Otto“ und „Anna“, wie geht’s – nach § 3 nicht mehr.' in ' '.join(page.split()), page
    assert '29. Abteilung' in page and 'Anlage' not in page

    # Dates and numbers without quotes, one enclosure, a private field.
    page = made(letter(date='2026-10-19', reference='4711', enclosures='Skizze', chat='PRIVAT'))
    assert '19.10.2026' in page and '4711' in page and 'Anlage\n' in page and 'PRIVAT' not in page, page
    assert 'Vorname' in made(letter(signature='Vorname')) and made(letter().replace('\n', '\r\n'))

    # Better no letter than a wrong one: the message is one line, names the field, and nothing is left behind.
    for source, reason in {
        letter(recipient=None): 'recipient fehlt',
        letter(sender_address='""'): 'sender_address fehlt',
        letter(subject=None): 'subject fehlt',
        letter(reference='1.10'): 'reference ist kein reiner Text',
        letter(recipient='[a, b]'): 'recipient ist kein reiner Text',
        BODY: 'fehlen die Felder',
        **{letter(f'Hallo,\n\n{part}\n'): 'geht im Brief nicht' for part in REFUSED},
    }.items():
        result, _ = make(source)
        assert result.returncode and not result.stdout and reason in result.stderr, (reason, result.stderr)
        assert len(result.stderr.splitlines()) == 1, result.stderr
        assert len(list(folder.iterdir())) == 1, list(folder.iterdir())
    assert run(folder/'fehlt.md').returncode and run().returncode and run('--unknown', 'x').returncode

    # A PDF that is there may be signed: it stays, and the new one gets a name of its own.
    note = folder/'Brief.md'
    note.write_text(letter())
    (folder/'Brief.pdf').write_text('signed')
    assert [run(note).stdout.strip() for _ in range(2)] == [str(folder/'Brief-2.pdf'), str(folder/'Brief-3.pdf')]
    assert (folder/'Brief.pdf').read_text() == 'signed'

    # A folder with the name of the PDF doesn't swallow it, nor does a link to one.
    folders = root/'folders'
    (folders/'Brief.pdf').mkdir(parents=True)
    (folders/'elsewhere').mkdir()
    (folders/'Brief-2.pdf').symlink_to('elsewhere')
    (folders/'Brief.md').write_text(letter())
    assert run(folders/'Brief.md').stdout.strip() == str(folders/'Brief-3.pdf') and (folders/'Brief-3.pdf').is_file()
    assert not any((folders/'Brief.pdf').iterdir()) and not any((folders/'elsewhere').iterdir())

    # Stopped while Typst still writes: no hidden copy of the letter stays.
    slow = root/'slow'
    slow.mkdir()
    (slow/'typst').write_text(f'#!/bin/sh\ntouch "{root}/started"\nsleep 0.5\n"{shutil.which("typst")}" "$@"\ntouch "{root}/ended"\n')
    (slow/'typst').chmod(0o755)
    for stop in (signal.SIGTERM, signal.SIGHUP):
        for mark in ('started', 'ended'):
            (root/mark).unlink(missing_ok=True)
        before = sorted(folders.iterdir())
        with subprocess.Popen([str(COMMAND), str(folders/'Brief.md')], stdout=subprocess.DEVNULL,
                              env={**os.environ, 'PATH': f'{slow}:{os.environ["PATH"]}'}) as running:
            for mark in ('started', 'ended'):
                end = time.monotonic() + 20
                while not (root/mark).exists():
                    assert time.monotonic() < end, f'Typst never {mark}'
                    time.sleep(0.01)
                if mark == 'started':
                    running.send_signal(stop)
        assert running.returncode and sorted(folders.iterdir()) == before, (stop, sorted(folders.iterdir()))

    # A draft is only pictures, away from the letters.
    before = sorted(folder.iterdir())
    pictures = run('--preview', note).stdout.splitlines()
    assert len(pictures) == 1 and Path(pictures[0]).read_bytes().startswith(b'\x89PNG')
    assert sorted(folder.iterdir()) == before

    # Markdown as people and agents write it.
    page = made(letter("""Ein *kursives*, **fettes**, _so_ __auch__ und ***beides***. Nachbar*innen und Kolleg*innen, mein_name_hier, 5 * 3 * 2.
Kein Umbruch, am
20. Dezember geht es weiter.  
Neue Zeile\\
und noch eine, \\*kein\\* Kursiv, 1\\. nein.

**Bitte *sehr* genau** und *leise **laut** leise*. [Ein Link (hier)](https://example.org/a_(b)), <a_b@example.org> und [Lücke] (so).

## Titel *eins* ##
2. Zwei
   geht weiter
3. Drei
   - innen

Danach:
- Punkt
- Zwei

  zweiter Absatz

Viele Grüße
"""))
    flat = ' '.join(page.split())
    for expected in ('Ein kursives, fettes, so auch und beides. Nachbar*innen und Kolleg*innen, mein_name_hier, 5 * 3 * 2.',
                     'Kein Umbruch, am 20. Dezember geht es weiter.', 'und noch eine, *kein* Kursiv, 1. nein.',
                     'Bitte sehr genau und leise laut leise. Ein Link (hier), a_b@example.org und [Lücke] (so).',
                     'Titel eins 2. Zwei geht weiter 3. Drei • innen Danach: • Punkt • Zwei zweiter Absatz Viele Grüße'):
        assert expected in flat, (expected, flat)
    assert 'Neue Zeile\n' in page

    # The usual sender stands once in the settings. The first letter that needs it gets the file made, and the next one the names of
    # what is still empty.
    store = settings/'phoenix-letter/settings.toml'
    assert not store.exists(), 'Letters with a sender of their own need no settings'
    own = letter(sender_name=None, sender_address=None)
    result, _ = make(own)
    assert 'name, street, town' in result.stderr and str(store) in result.stderr and store.stat().st_mode & 0o077 == 0, result.stderr
    empty = store.read_text()
    assert run('--settings').stdout.strip() == str(store) and store.read_text() == empty
    store.write_text(empty.replace('name    = ""', 'name    = "Otto Muster"').replace('street  = ""', 'street  = "Weg 1"'))
    result, _ = make(own)
    assert 'missing: town.' in result.stderr, result.stderr
    store.write_text(store.read_text().replace('town    = ""', 'town    = "54321 Ort"').replace('contact = ""', 'contact = "Tel. 5"'))
    filled = store.read_text()
    page = made(own)
    assert all(part in page for part in ('Otto Muster', 'Weg 1', '54321 Ort', 'Tel. 5')) and store.read_text() == filled
    # A letter by somebody else gets nothing of it, also when something is missing there.
    page = made(letter())
    assert 'Erika Beispiel' in page and 'Otto' not in page and 'Tel. 5' not in page
    result, _ = make(letter(sender_address=None))
    assert 'sender_address fehlt' in result.stderr
    # An app's own folder for settings, such as a capsule.
    os.environ['PHOENIX_LETTER_FOLDER'] = str(root/'capsule')
    assert run('--settings').stdout.strip() == str(root/'capsule/settings.toml') and (root/'capsule/settings.toml').read_text() == empty
print('PASS: command, Markdown, usual sender, refused letters, drafts, and no file replaced')
