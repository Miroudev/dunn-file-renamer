"""Run on a fresh fictional corpus only."""
import json
import shutil
import subprocess
import tempfile
import threading
import time
from pathlib import Path
from statistics import mean
import psutil
from docx import Document
from reportlab.pdfgen.canvas import Canvas
from dunn.files import History, preview

TOPICS = [
    ("English", "Invoice|Training plan|Research report|Meeting notes|Budget",
     "solar panels|robotics|gardening|music|cycling|photography|baking"),
    ("French", "Facture|Plan de formation|Rapport de recherche|Réunion|Budget",
     "énergie solaire|robotique|jardinage|musique|cyclisme|photographie|pâtisserie"),
    ("Arabic", "فاتورة|خطة تدريب|تقرير بحث|اجتماع|ميزانية",
     "الطاقة الشمسية|الروبوتات|البستنة|الموسيقى|الدراجات|التصوير|الخبز")
]


def corpus(root):
    for i in range(100):
        lang, kinds, themes = TOPICS[i % 3]
        kind = kinds.split('|')[i // 3 % 5]
        theme = themes.split('|')[i // 15]
        code = f'D{100+i}'
        line = f'{kind} - {theme}. {code}. ' + [
            'The team reviewed equipment costs for the school workshop.',
            "L’équipe a vérifié les coûts du matériel pour l’atelier scolaire.",
            'راجع الفريق تكاليف المعدات للورشة المدرسية.'][i % 3]
        ext = (['txt','docx'] if i%3==2 else ['pdf','txt','docx'])[i//3 % (2 if i%3==2 else 3)]
        p = root / f'file{i:03}.{ext}'
        if ext == 'pdf':
            c = Canvas(str(p))
            c.drawString(40, 700, line)
            c.save()
        elif ext == 'docx':
            d = Document()
            d.add_paragraph(line)
            d.save(p)
        else:
            p.write_text(line, encoding='utf8')
        yield p, lang, kind, theme, code


def monitor(stop, ram, gpu):
    smi = shutil.which('nvidia-smi')
    while not stop.is_set():
        total = 0
        for proc in psutil.process_iter(['name','memory_info']):
            if (proc.info['name'] or '').lower().startswith('ollama') and proc.info['memory_info']:
                total += proc.info['memory_info'].rss
        ram.append((psutil.Process().memory_info().rss/2**20, total/2**20))
        if smi:
            try:
                out = subprocess.check_output([smi,'--query-gpu=utilization.gpu,memory.used',
                    '--format=csv,noheader,nounits'], creationflags=subprocess.CREATE_NO_WINDOW)
                gpu.append(list(map(int,out.splitlines()[0].split(b','))))
            except (OSError, ValueError, subprocess.SubprocessError):
                smi = None
        stop.wait(.5)


def run(root):
    data = list(corpus(root))
    stop, ram, gpu = threading.Event(), [], []
    worker = threading.Thread(target=monitor,args=(stop,ram,gpu),daemon=True)
    worker.start()
    names, rows, results = {p.name.casefold() for p,*_ in data}, [], []
    start = time.perf_counter()
    for p,lang,kind,theme,code in data:
        t = time.perf_counter()
        try:
            token, stem = preview(p,names)
            rows.append((p,token,stem))
        except Exception as exc:
            print(type(exc).__name__,str(exc),flush=True)
            if not results:
                raise
            stem = ''
        hit = all(w.casefold() in stem.casefold() for w in (kind.split()[0],theme.split()[0]))
        results.append([lang,p.suffix,kind,theme,code,stem,hit,code.casefold() in stem.casefold(),time.perf_counter()-t])
        if len(results)%10==0:
            print(len(results),stem,flush=True)
    elapsed = time.perf_counter()-start
    stop.set()
    worker.join()
    print('seconds', elapsed,'first',results[0][-1], 'peak Python and Ollama MiB',
          [max(a) for a in zip(*ram)])
    if gpu:
        print('GPU samples, mean %, max %, peak MiB',len(gpu),mean(x for x,y in gpu),
              max(x for x,y in gpu),max(y for x,y in gpu))
    for lang,*_ in TOPICS:
        subset = [r for r in results if r[0]==lang]
        print(lang,len(subset),sum(r[6] for r in subset),sum(r[7] for r in subset),mean(r[-1] for r in subset))
    Path('benchmark.log').write_text(json.dumps(results,ensure_ascii=False),encoding='utf8')
    db = root.parent/'history.sqlite'
    h = History(db)
    t = time.perf_counter()
    for row in rows:
        h.rename('fiction',*row)
    h.db.close()
    h = History(db)
    for row in h.latest():
        h.undo(row)
    h.db.close()
    assert all(p.exists() for p,*_ in data)
    print('renamed and restored',len(rows),time.perf_counter()-t)


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder)/'fiction'
        root.mkdir()
        run(root)
