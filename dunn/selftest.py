"""Noninteractive frozen runtime smoke test with a private disposable journal."""
import os
import tempfile
from pathlib import Path
from zipfile import ZipFile


def smoke(offline):
    from .reader import Reader
    from .setup_ai import detect, sample, guide
    from .__main__ import App
    with tempfile.TemporaryDirectory(prefix='DunnCheck-') as root:
        os.environ['LOCALAPPDATA']=root
        app=App()
        reader=Reader()
        try:
            app.update()
            if app.screen!='Folder':
                return 2
            p=Path(root)/'sample.docx'
            with ZipFile(p,'w') as archive:
                archive.writestr('[Content_Types].xml','<Types/>')
                archive.writestr('word/document.xml',
                    '<document xmlns="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
                    '<body><p><t>Garden budget</t></p></body></document>')
            if reader(p)!='Garden budget':
                return 3
            if not offline and (detect()!='ready' or not sample().endswith('.txt')):
                return 4
            guide(app)
            app.update()
            return 0
        finally:
            reader.close()
            app.close()
