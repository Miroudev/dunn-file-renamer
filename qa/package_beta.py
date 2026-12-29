"""Build a source-only Windows asset with an explicit file list."""
from pathlib import Path
from hashlib import sha256
from zipfile import ZipFile, ZIP_DEFLATED

ROOT=Path(__file__).resolve().parents[1]
DEST=ROOT/'release-output'/'Dunn-File-Renamer-0.9.0-beta.1-Windows-x64.zip'


def build():
    DEST.parent.mkdir(exist_ok=True)
    files=['Launch Dunn.bat','launch.py','requirements-win.lock','START-HERE.txt',
           'LICENSE','NOTICES.md','PRIVACY.md','SUPPORT.md','RELEASES.md','README.md',
           'requirements.txt','requirements-dev.txt','benchmark.py','test_development.py',
           'test_dunn.py','test_setup.py','qa/VALIDATION.md','qa/__init__.py','qa/beta.py',
           'qa/package_beta.py','qa/fixtures.py','qa/heldout.txt','qa/cpu.py','qa/release.py',
           '.gitignore']
    files.extend('dunn/'+p.name for p in sorted((ROOT/'dunn').glob('*.py')))
    files.extend('qa/preview/'+n+'.png' for n in ('Folder','Setup','Sample','Review','History'))
    with ZipFile(DEST,'w',ZIP_DEFLATED,compresslevel=9) as archive:
        for name in files:
            path=ROOT/name
            if path.is_symlink() or not path.resolve().is_relative_to(ROOT):
                raise ValueError(name)
            data=path.read_bytes()
            if name.endswith(('.bat','.txt')):
                data=data.replace(b'\r\n',b'\n').replace(b'\n',b'\r\n')
            archive.writestr('Dunn/'+name,data)
    with ZipFile(DEST) as z:
        assert z.testzip() is None
    checksum=sha256(DEST.read_bytes()).hexdigest()
    DEST.with_suffix('.zip.sha256').write_text(checksum+'  '+DEST.name+'\n',encoding='ascii')
    print(DEST,DEST.stat().st_size,checksum)


if __name__=='__main__':
    build()
