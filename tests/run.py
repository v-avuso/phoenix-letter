"""Run all letter checks on this folder. With the path of Omd2Typst's main.js also the Markdown export.

Needs Git, Typst, Liberation Sans and Poppler; the export also Node, pypdf and veraPDF. Uses only temporary vaults.
"""
import os
from pathlib import Path
import subprocess
import sys
import tarfile
import tempfile

tests = Path(__file__).resolve().parent
plugin = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else None
assert plugin is None or plugin.is_file(), 'Pass the installed Omd2Typst main.js'


def run(*command):
    subprocess.run([str(part) for part in command], check=True)


def download(folder, scratch):
    """What a download of the project holds: committed or not, but without what .gitattributes leaves out."""
    def git(*command):
        return subprocess.run(['git', '-C', str(tests.parent), *command], check=True, stdout=subprocess.PIPE, env={
            **os.environ, 'GIT_INDEX_FILE': str(scratch/'index'), 'GIT_OBJECT_DIRECTORY': str(scratch/'objects'),
            'GIT_ALTERNATE_OBJECT_DIRECTORIES': objects}).stdout

    # Everything goes to an index and objects of its own: the repository stays as it is.
    objects = subprocess.check_output(['git', '-C', str(tests.parent), 'rev-parse', '--path-format=absolute',
                                       '--git-path', 'objects'], text=True).strip()
    (scratch/'objects').mkdir(parents=True)
    git('add', '--all')
    archive = scratch/'package.tar'
    archive.write_bytes(git('archive', git('write-tree').decode().strip()))
    with tarfile.open(archive) as files:
        files.extractall(folder, filter='data')
    assert not (folder/'tests').exists(), '.gitattributes no longer leaves out the tests'


with tempfile.TemporaryDirectory(prefix='phoenix-letter-checks-') as directory:
    root = Path(directory)
    # The package under test is what others get and nothing else: neither a file that stays out of it, nor an
    # installed copy or a package that Typst would have to download, may help it to pass.
    package = root/'packages/local/phoenix-letter/0.1.0'
    package.mkdir(parents=True)
    download(package, root/'scratch')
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
    # The command reads Markdown with one package, which Typst downloads once.
    del os.environ['TYPST_PACKAGE_CACHE_PATH']
    run(sys.executable, tests/'cli.py', package/'bin/phoenix-letter')

    if plugin:
        adapters = root/'adapters'
        adapters.mkdir()
        (adapters/'phoenix-letter.typ').symlink_to(package/'adapters/omd2typst/phoenix-letter.typ')
        target = root/'vault/3-misc/phoenix-typst/omd2typst'
        target.parent.mkdir(parents=True)
        target.symlink_to(adapters, target_is_directory=True)
        run('node', tests/'omd2typst.cjs', plugin, root/'vault')
