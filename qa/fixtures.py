from pathlib import Path
from docx import Document
from reportlab.pdfgen.canvas import Canvas


base = Path(__file__).resolve().parent
cases = [line.split('|') for line in (base/'heldout.txt').read_text('utf8').splitlines()]


def make(i, folder):
    if i <= len(cases):
        lang,_,_,line = cases[i-1]
    else:
        lang = 'EN'
        subject = ['Coral','Orchid','Meteor','Seabird','Glacier'][i%5]
        line = f'{subject} survey F{i:04}. Field observations from station {i%17}.'
    ext = (['txt','docx'] if lang=='AR' else ['pdf','docx','txt','txt'])[i% (2 if lang=='AR' else 4)]
    p = folder/f'File_{i:03}.{ext}'
    if ext=='txt':
        p.write_text(line,encoding='utf8')
    elif ext=='docx':
        doc=Document()
        doc.add_paragraph(line)
        doc.save(p)
    else:
        c=Canvas(str(p))
        c.drawString(20,700,line)
        c.save()
    return p
