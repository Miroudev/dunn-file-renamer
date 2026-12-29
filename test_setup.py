"""Exercise the real GUI without starting browsers or downloading a model."""
import time
import os
import sys
import subprocess
from unittest.mock import patch
import customtkinter as ui
from dunn.__main__ import App
from dunn import setup_ai


def test_setup_consent_and_retry(tmp_path):
    # Use a fresh Tcl interpreter and process-global CustomTkinter state.
    subprocess.run([sys.executable, __file__], env=dict(os.environ,LOCALAPPDATA=str(tmp_path)),
                   timeout=60,check=True)


def journey():
    app = App()
    app.update()
    try:
        with patch.object(setup_ai, 'detect', side_effect=['missing','offline','model','model','ready']), \
             patch.object(setup_ai.os, 'startfile') as site, \
             patch.object(setup_ai.messagebox, 'askyesno', side_effect=[False,True,False,True,True]) as confirm, \
             patch.object(setup_ai, 'pull', side_effect=[OSError(),None]) as download, \
             patch.object(setup_ai, 'sample', return_value='Garden.txt') as sample:
            setup_ai.guide(app)
            win = app.grab_current()

            def click(text, expected=''):
                deadline = time.monotonic()+6
                while time.monotonic()<deadline:
                    app.update()
                    labels = [c.cget('text') for c in win.winfo_children() if isinstance(c,ui.CTkLabel)]
                    if expected in ' '.join(labels):
                        for group in win.winfo_children():
                            for c in group.winfo_children():
                                if isinstance(c,ui.CTkButton) and c.cget('text')==text and c.cget('state')=='normal':
                                    c.invoke()
                                    return
                    time.sleep(.02)
                raise AssertionError((text,labels))

            click('Get Ollama','2.1 GB')
            site.assert_not_called()
            click('Get Ollama')
            site.assert_called_once_with('https://ollama.com/download/windows')
            click('Check again')
            click('Check again','unavailable')
            click('Download model','986 MB')
            download.assert_not_called()
            click('Download model')
            click('Check again','Download failed')
            click('Download model')
            click('Test sample')
            click('Done','Garden.txt')
            assert download.call_count==2 and confirm.call_count==5
            assert all(c.kwargs['default']=='no' for c in confirm.call_args_list)
            sample.assert_called_once()
    finally:
        app.close()


if __name__=='__main__':
    journey()
