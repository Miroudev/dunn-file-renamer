"""Fictional document review. Run with python -m qa.release on Windows."""
from tempfile import TemporaryDirectory
from pathlib import Path
from docx import Document
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas
from dunn.reader import Reader
from dunn.documents import suggest

def examples(root):
    pdfmetrics.registerFont(TTFont('Sample', 'C:/Windows/Fonts/arial.ttf'))
    for i,(title,body) in enumerate([
        ('Compte rendu du conseil municipal', 'La mairie prévoit une nouvelle piste cyclable à Genève.'),
        ('Devis de rénovation du théâtre', 'Les sièges du balcon seront remplacés en février.'),
        ('تقرير صيانة المكتبة', 'تم إصلاح النوافذ في القاعة الرئيسية'),
        ('خطة زراعة الزيتون', 'سيبدأ العمل في الحقول خلال الربيع'),
        ('Wetland restoration budget', 'The site team will reserve funds for reeds and fencing.')]):
        p=root/f'{i}.pdf'
        c=Canvas(str(p))
        for page in range(12):
            c.setFont('Sample',13)
            for j,line in enumerate([title]+[body]*21):
                c.drawString(32,760-25*j,line[::-1] if i in (2,3) else line)
            c.showPage()
        c.save()
        yield p
    for i,text in enumerate([
        'Hi everyone,\nThanks for taking time to read this.\nSubject: Harbor Bridge inspection schedule\nWe need to book an engineer.',
        'For internal use only\nPage 1 of 40\nAnnual greenhouse energy report\nMost of our expenses came from heating.',
        'Hey Sam, can you check with the team before Friday? The pottery workshop needs a kiln repair estimate before we reopen.',
        'I wanted to follow up after our call. We agreed on a new delivery schedule for the orchard produce boxes.',
        'Meeting notes\nTopic: Riverside clinic volunteer training\nWe talked about sign-in and emergency contacts.']):
        p=root/(f'{i}.docx' if i%2 else f'{i}.txt')
        text+='\n'+'\n'.join(f'Item {j}. We will ask for more information once the office opens next week.' for j in range(600))
        if i%2:
            d=Document()
            d.add_paragraph(text)
            d.save(p)
        else:
            p.write_text(text,encoding='utf8')
        yield p

if __name__=='__main__':
    with TemporaryDirectory() as folder:
        read=Reader()
        try:
            for path in examples(Path(folder)):
                try:
                    text=read(path)
                    print(path.name,repr(text[:45]),suggest(text),flush=True)
                except Exception as exc:
                    print(path.name,exc,flush=True)
        finally:
            read.close()
