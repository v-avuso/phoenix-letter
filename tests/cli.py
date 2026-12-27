"""The command phoenix-letter with made-up letters: what lands in the PDF, what it refuses, and that no file is ever replaced."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile

COMMAND = Path(sys.argv[1]).resolve()
HEAD = {
    'sender_name': 'Erika Beispiel',
    'sender_address': 'Musterstraße 12, 12345 Musterstadt',
    'recipient': '|\n  Stadtverwaltung Musterstadt\n  29. Abteilung\n  Rathausstraße 1\n  12345 Musterstadt',
    'subject': 'Danke für den Park',
}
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

    # Typst reports the download of its package the first time.
    make(letter())

    # The example that everybody starts from.
    example = run('--example').stdout
    page = made(example)
    for expected in ('PG 00 123/26', '19.10.2026', 'Ein Vorschlag', 'Anlagen', 'Skizze des Hochbeets'):
        assert expected in page, expected
    assert page.rindex('Erika Beispiel') < page.index('Anlagen'), 'Enclosures belong below the name'

    # Signs that mean something to Typst stay what they are, and Typst in a comment is no part of the letter.
    page = made(letter('Hallo,\n\nerika@example.org zahlt 5 $ und #1 an "Otto" und „Anna“, wie geht\'s -- nach § 3 _nicht_ *mehr*. <!--raw-typst GEHEIM -->\n\nViele Grüße\n'))
    assert 'erika@example.org zahlt 5 $ und #1 an „Otto“ und „Anna“, wie geht’s – nach § 3 nicht mehr.' in ' '.join(page.split()), page
    assert 'GEHEIM' not in page and '29. Abteilung' in page and 'Anlage' not in page

    # Dates and numbers without quotes, one enclosure, a private field.
    page = made(letter(date='2026-10-19', reference='4711', enclosures='Skizze', chat='PRIVAT'))
    assert '19.10.2026' in page and '4711' in page and 'Anlage\n' in page and 'PRIVAT' not in page, page
    assert 'Vorname' in made(letter(signature='Vorname')) and made(letter().replace('\n', '\r\n'))

    # Better no letter than a wrong one: the message is one line, names the field, and nothing is left behind.
    for source, reason in {
        letter(recipient=None): 'recipient fehlt',
        letter(sender_name=None): 'sender_name fehlt',
        letter(sender_address='""'): 'sender_address fehlt',
        letter(subject=None): 'subject fehlt',
        letter(reference='1.10'): 'reference ist kein reiner Text',
        letter(recipient='[a, b]'): 'recipient ist kein reiner Text',
        BODY: 'fehlen die Felder',
        letter('![Haus](../haus.png)'): 'muss im Ordner des Briefs liegen',
        letter('![Haus](/etc/haus.png)'): 'muss im Ordner des Briefs liegen',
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

    # A draft is only pictures, away from the letters.
    before = sorted(folder.iterdir())
    pictures = run('--preview', note).stdout.splitlines()
    assert len(pictures) == 1 and Path(pictures[0]).read_bytes().startswith(b'\x89PNG')
    assert sorted(folder.iterdir()) == before

    # The usual sender fills what a letter leaves out, and only sender fields count there.
    (settings/'phoenix-letter').mkdir(parents=True)
    (settings/'phoenix-letter/sender.yaml').write_text(
        'sender_name: Otto Muster\nsender_address: Weg 1, 54321 Ort\nsubject: FALSCH\n')
    page = made(letter(sender_name=None, sender_address=None))
    assert 'Otto Muster' in page and '54321 Ort' in page
    page = made(letter())
    assert 'Erika Beispiel' in page and 'Otto' not in page
    result, _ = make(letter(subject=None))
    assert 'subject fehlt' in result.stderr
print('PASS: command, usual sender, refused letters, drafts, and no file replaced')
