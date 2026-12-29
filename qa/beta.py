"""Validate an extracted source release using a separate local folder and journal."""
from pathlib import Path
import os
import runpy
import sys
import subprocess
import tempfile
import zipfile
import hashlib


def run(archive, temp):
    if temp:
        root=Path(temp)
        os.environ['LOCALAPPDATA']=str(root/'Journal')
        with zipfile.ZipFile(archive) as z:
            assert z.testzip() is None
            z.extractall(root)
        folder=root/'Dunn'
        setup=runpy.run_path(str(folder/'launch.py'))
        prepare=setup['prepare']
        assert prepare(lambda:False)==(None,False)
        assert not list(folder.glob('.dunn-*'))
        libs,first=prepare(lambda:True)
        assert first
        print('First install complete',flush=True)
        def unexpected():
            raise AssertionError('Unexpected network setup')
        assert prepare(unexpected)==(libs,False)
        sys.path.extend([str(libs),str(folder)])
        import customtkinter, psutil, PIL, pypdf, defusedxml, darkdetect, packaging
        for m in [customtkinter,psutil,PIL,pypdf,defusedxml,darkdetect,packaging]:
            assert Path(m.__file__).is_relative_to(libs)
        from dunn.selftest import smoke
        assert smoke(False)==0
        from dunn.files import History,identity
        path=root/'File_001.txt'
        path.write_text('Fictional garden budget',encoding='utf8')
        original=hashlib.sha256(path.read_bytes()).digest()
        db=root/'history.sqlite'
        journal=History(db)
        new=journal.rename('test',path,identity(path),'Garden_budget')
        assert new.exists() and not path.exists()
        journal.db.close()
        journal=History(db)
        journal.undo(journal.latest()[0])
        journal.db.close()
        assert hashlib.sha256(path.read_bytes()).digest()==original
        print('Private imports, repeat setup, GUI, parser process, local AI, rename and restart undo passed.')


if __name__=='__main__':
    if len(sys.argv)==3:
        run(Path(sys.argv[1]).resolve(),sys.argv[2])
    else:
        # Let the test process release loaded Windows extension DLLs before cleanup.
        with tempfile.TemporaryDirectory(prefix='Dunn beta ') as root:
            subprocess.run([sys.executable,'-I','-S',__file__,sys.argv[1],root],check=True)
