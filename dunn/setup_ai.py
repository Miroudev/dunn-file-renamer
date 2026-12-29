"""Local AI setup. Only explicit user actions can open a site or request a pull."""
import http.client
import json
import os
import queue
import shutil
import tempfile
import threading
from pathlib import Path
from tkinter import messagebox
import customtkinter as ui
import psutil
from .theme import PAPER, MUTED, label, button, frame
from .documents import MODEL, suggest
from .reader import Reader

SITE = 'https://ollama.com/download/windows'


def installed():
    return bool(shutil.which('ollama.exe') or
                (Path(os.environ['LOCALAPPDATA'])/'Programs/Ollama/ollama.exe').is_file())


def detect():
    conn = http.client.HTTPConnection('127.0.0.1',11434,timeout=3)
    try:
        conn.request('GET','/api/tags')
        response=conn.getresponse()
        if response.status!=200:
            return 'offline'
        models=json.loads(response.read(1048576))['models']
        return 'ready' if any(m.get('name')==MODEL for m in models) else 'model'
    except (OSError,http.client.HTTPException,ValueError,TypeError,KeyError,AttributeError):
        return 'offline' if installed() else 'missing'
    finally:
        conn.close()


def pull(progress):
    conn=http.client.HTTPConnection('127.0.0.1',11434,timeout=120)
    try:
        conn.request('POST','/api/pull',json.dumps({'model':MODEL,'stream':True}),
                     {'Content-Type':'application/json'})
        response=conn.getresponse()
        if response.status==200:
            while line:=response.readline(65536):
                event=json.loads(line)
                if event.get('status')=='success':
                    return
                if event.get('error'):
                    break
                if event.get('total'):
                    progress(f"Downloading Qwen • {event.get('completed',0)//1000000} of {event['total']//1000000} MB")
        raise OSError('Download incomplete')
    finally:
        conn.close()


def sample():
    with tempfile.TemporaryDirectory(prefix='DunnSample-') as folder:
        path=Path(folder)/'Example.txt'
        path.write_text('Harbor garden budget G42\nSeeds and tools for the community garden.',encoding='utf8')
        return suggest(Reader()(path))+path.suffix


def guide(app):
    if app.busy:
        return
    win=ui.CTkToplevel(app,fg_color=PAPER)
    win.title('Dunn • Local AI setup')
    win.transient(app)
    win.geometry('535x350')
    win.grab_set()
    label(win,'Set up local AI',22,True).pack(pady=(24,8))
    label(win,'Ollama    /    Qwen2.5 1.5B',14,color=MUTED).pack()
    status=label(win,'Checking this computer…',15,height=122,wraplength=466,justify='center')
    status.pack(pady=6)
    actions=frame(win)
    actions.pack()
    messages=queue.Queue()
    busy=False

    def close():
        if not busy:
            win.destroy()

    win.protocol('WM_DELETE_WINDOW',close)

    def ask_site():
        if messagebox.askyesno('Ollama for Windows','Open the official Ollama download page?\n'
                'Approximately 2.1 GB to download. Allow at least 4 GB for installation.\n'
                'Run OllamaSetup.exe, open Ollama, then return here and click Check again.',
                parent=win,default='no'):
            try:
                os.startfile(SITE)
            except OSError:
                status.configure(text='Open '+SITE+' in your browser, then run the Windows installer.')

    def ask_model():
        if messagebox.askyesno('Download Qwen2.5 1.5B?',
                'Allow Ollama to download about 986 MB from its registry? No documents will be sent.',
                parent=win,default='no'):
            run('download')

    def show(state,detail=''):
        nonlocal busy
        busy=False
        for child in actions.winfo_children():
            child.destroy()
        def add(text,fn,style='outline'):
            button(actions,text,fn,style).pack(side='left',padx=5)
        if state=='missing':
            detail='Ollama was not detected. Install it from the official site (about 2.1 GB), then open it and check again.'
            add('Get Ollama',ask_site,'primary')
        elif state=='offline':
            detail='Ollama appears installed but is unavailable. Open it from Start, then check again. Dunn needs the local service on port 11434.'
        elif state=='model':
            detail='Ollama is running. Download the local model (about 986 MB) to suggest filenames.'
            add('Download model',ask_model,'primary')
        elif state=='ready':
            detail='Local model found. Test it with a fictional garden budget. No personal files will be opened.'
            add('Test sample',lambda:run('test'),'primary')
        if state not in ('ready','success'):
            add('Check again',lambda:run('check'))
        add('Done' if state=='success' else 'Close',close)
        status.configure(text=detail)

    def worker(task):
        try:
            if task=='download':
                pull(lambda msg:messages.put(('progress',msg)))
            if task=='test':
                messages.put(('success','Sample passed\nExample.txt   →   '+sample()))
            else:
                messages.put((detect(),''))
        except Exception:
            error=('Download failed. Check your connection, free disk space and Ollama, then retry.'
                   if task=='download' else 'Local AI could not run. Close memory-heavy apps, restart Ollama and check the model. This device may lack enough memory or CPU support.')
            messages.put(('error',error))

    def poll():
        while not messages.empty():
            state,text=messages.get()
            if state!='progress':
                return show(state,text)
            status.configure(text=text)
        win.after(150,poll)

    def run(task):
        nonlocal busy
        busy=True
        for child in actions.winfo_children():
            child.configure(state='disabled')
        status.configure(text={'check':'Checking this computer…','test':'Testing the fictional sample…',
                               'download':'Requesting the model from Ollama…'}[task])
        threading.Thread(target=worker,args=(task,),daemon=True).start()
        win.after(150,poll)

    if psutil.virtual_memory().total < 3*1024**3:
        messagebox.showwarning('Low memory','Less than 3 GB RAM detected. Local AI may fail. '
                               'Close other applications and test the sample first.',parent=win)
    run('check')
