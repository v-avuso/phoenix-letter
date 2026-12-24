"""Run all letter checks on this folder. With the path of Omd2Typst's main.js also the Markdown export.

Needs Typst, Liberation Sans and Poppler; the export also Node, pypdf and veraPDF. Uses only temporary vaults.
"""
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

tests = Path(__file__).resolve().parent
plugin = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else None
assert plugin is None or plugin.is_file(), 'Pass the installed Omd2Typst main.js'


def run(*command):
    subprocess.run([str(part) for part in command], check=True)


with tempfile.TemporaryDirectory(prefix='phoenix-letter-checks-') as directory:
    root = Path(directory)
    # The package under test is this folder and nothing else: an installed copy, or a package that
    # Typst would have to download, must not help it to pass.
    package = root/'packages/local/phoenix-letter/0.1.0'
    package.parent.mkdir(parents=True)
    shutil.copytree(tests.parent, package, symlinks=True)
    os.environ.update(TYPST_PACKAGE_PATH=str(root/'packages'), TYPST_PACKAGE_CACHE_PATH=str(root/'cache'))

    for fixture in ('standalone', 'dates'):
        run('typst', 'compile', '--pdf-standard', 'ua-1', tests/f'{fixture}.typ', root/f'{fixture}.pdf')
    solid = root/'solid-link.typ'
    solid.write_text((tests/'standalone.typ').read_text().replace('  sender:', '  link-underline: "solid",\n  sender:', 1)
                     + '\n#link("https://www.gesetze-im-internet.de/bbaug/__3.html")[Beteiligung der Öffentlichkeit]\n')
    run('typst', 'compile', '--pdf-standard', 'ua-1', solid, root/'solid-link.pdf')
    run(sys.executable, tests/'content.py')
    run(sys.executable, tests/'pagination.py')
    assert not (root/'cache').exists(), 'The template must not need any other package'

    if plugin:
        adapters = root/'adapters'
        adapters.mkdir()
        (adapters/'phoenix-letter.typ').symlink_to(package/'adapters/omd2typst/phoenix-letter.typ')
        target = root/'vault/3-misc/phoenix-typst/omd2typst'
        target.parent.mkdir(parents=True)
        target.symlink_to(adapters, target_is_directory=True)
        run('node', tests/'omd2typst.cjs', plugin, root/'vault')
