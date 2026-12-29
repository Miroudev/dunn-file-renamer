import os
import subprocess
import sys
from unittest.mock import patch
from zipfile import ZipFile

import pytest
from dunn.__main__ import App
from dunn.documents import extract, grounded_title, Skip
from dunn.files import History, identity
from dunn.review import Row, validate
from dunn.reader import Reader
from test_dunn import finish


def test_docx_line_breaks_and_heading(tmp_path):
    from docx import Document
    from dunn.documents import title_context
    p=tmp_path/'fiction.docx'
    d=Document()
    d.add_paragraph('For internal use only\nPage 1 of 3\nAnnual rainfall report\n'+'Details '*5000)
    d.save(p)
    text=title_context(extract(p))
    assert text.startswith('Annual rainfall report\n') and len(text)<=2000


@pytest.mark.parametrize('missing,models,result',[
    (True,None,'missing'),(False,None,'offline'),(True,[],'model'),
    (False,[{'name':'qwen2.5:1.5b'}],'ready')])
def test_setup_detection(missing,models,result):
    import json
    from dunn.setup_ai import detect
    with patch('dunn.setup_ai.installed',return_value=not missing), \
         patch('http.client.HTTPConnection') as http:
        conn=http.return_value
        if models is None:
            conn.request.side_effect=OSError()
        response=conn.getresponse.return_value
        response.status=200
        response.read.return_value=json.dumps({'models':models}).encode()
        assert detect()==result
        conn.request.assert_called_once_with('GET','/api/tags')


def test_long_names_and_extension(app,tmp_path):
    p=tmp_path/('W'*111+'.DOCX')
    app.rows=[Row(p,'fiction','W'*119,'Ready')]
    app.show('Review')
    app.update_idletasks()
    _,name,entry,ext,_=app.slots[0]
    assert name.cget('text')==p.name and entry.get()=='W'*119
    assert ext.cget('text')=='.DOCX'
    assert app.search.cget('placeholder_text')=='Search files'
    app.rows=[]
    app.render()


@pytest.mark.parametrize('operation', ['rename','undo'])
@pytest.mark.parametrize('after', [False,True])
def test_process_interruption(tmp_path,operation,after):
    src=tmp_path/'a.txt'
    dst=tmp_path/'b.txt'
    src.write_text('fiction')
    # Terminate a real child without unwinding Python or closing the journal.
    program = """
import os, sys
from pathlib import Path
from dunn import files
src = Path(sys.argv[1])
h = files.History(src.parent/'db')
undo = sys.argv[2]=='undo'
if undo:
    h.rename('old',src,files.identity(src),'b')
real = files.move
def crash(*args):
    if sys.argv[3]=='True':
        real(*args)
    os._exit(29)
files.move=crash
if undo:
    h.undo(h.latest()[0])
else:
    h.rename('new',src,files.identity(src),'b')
"""
    result=subprocess.run([sys.executable,'-c',program,str(src),operation,str(after)])
    assert result.returncode==29
    h=History(tmp_path/'db')
    renamed=after != (operation=='undo')
    assert bool(h.latest())==renamed==dst.exists()
    if renamed:
        h.undo(h.latest()[0])
    assert src.read_text()=='fiction' and not dst.exists()
    h.db.close()


def test_xml_depth_and_external_references(tmp_path):
    p=tmp_path/'example.docx'
    for xml,reason in [
        ('<x>'*257+'</x>'*257,'XML nesting limit'),
        ('<!DOCTYPE x SYSTEM "https://example.invalid/fiction"><x/>','Unsafe XML'),
        ('<!DOCTYPE x [<!ENTITY word "fiction">]><x>&word;</x>','Unsafe XML')]:
        with ZipFile(p,'w') as archive:
            archive.writestr('[Content_Types].xml','')
            archive.writestr('word/document.xml',xml)
        with pytest.raises(Skip,match=reason):
            extract(p)


def test_limits(tmp_path):
    with ZipFile(tmp_path/'bad.docx','w') as archive:
        archive.writestr('[Content_Types].xml','')
        archive.writestr('word/document.xml','<!DOCTYPE doc><doc/>')
    with pytest.raises(Skip,match='Unsafe XML'):
        extract(tmp_path/'bad.docx')
    p=tmp_path/'p.txt'
    p.write_bytes(b'hello\x01there')
    with pytest.raises(Skip):
        extract(p)
    with p.open('wb') as f:
        f.truncate(21*1024**2)
    with pytest.raises(Skip):
        extract(p)
    os.link(p,tmp_path/'linked.txt')
    with pytest.raises(Skip):
        identity(p)


def test_source_language():
    assert grounded_title('piano','حفلة العزف على البيانو A45')=='حفلة_العزف_على_البيانو_A45'
    with pytest.raises(Skip):
        grounded_title('../escape','fiction')
    assert grounded_title('وصفة_شوربة_العدس_L25.', 'وصفة شوربة العدس L25. النص')=='وصفة_شوربة_العدس_L25'
    assert grounded_title('The_paddler_returns_oars','Canoe lease C81. The paddler returns oars.')=='Canoe_lease_C81'


@pytest.mark.parametrize('over_memory',[False,True])
def test_parser_watchdog(tmp_path,over_memory):
    from unittest.mock import Mock
    reader=Reader()
    child=reader.worker=Mock()
    reader.pipe=Mock()
    reader.pipe.poll.return_value=False
    reader.process=Mock()
    reader.process.memory_info.return_value.rss=400 * 1024**2 if over_memory else 1
    with patch('dunn.reader.time.monotonic',side_effect=[0,1 if over_memory else 13]):
        with pytest.raises(Skip,match='resource limit'):
            reader(tmp_path/'fiction.pdf')
    child.terminate.assert_called_once()
    assert reader.worker is None


def test_restart_partial_batch(tmp_path):
    journal=tmp_path/'db'
    h=History(journal)
    a,b=tmp_path/'a.txt',tmp_path/'b.txt'
    a.write_text('first')
    b.write_text('second')
    h.rename('partial',a,identity(a),'Updated')
    with patch('dunn.files.move',side_effect=KeyboardInterrupt),pytest.raises(KeyboardInterrupt):
        h.rename('partial',b,identity(b),'Other')
    h.db.close()
    h=History(journal)
    assert len(h.latest())==1 and not a.exists() and b.read_text()=='second'
    h.undo(h.latest()[0])
    assert a.read_text()=='first'
    h.db.close()


def test_changed_during_inference(tmp_path):
    from dunn.files import preview
    path=tmp_path/'source.txt'
    path.write_text('Original')
    def change(_):
        path.write_text('A much longer document')
        return 'Another'
    with pytest.raises(Skip,match='Changed'):
        preview(path,set(),change)


def test_undo_with_replaced_target(tmp_path):
    h=History(tmp_path/'journal')
    p=tmp_path/'input.txt'
    p.write_text('Fictional text')
    renamed=h.rename('batch',p,identity(p),'Reviewed')
    renamed.write_text('External edit to the fictional text')
    with pytest.raises(Skip,match='changed'):
        h.undo(h.latest()[0])
    assert len(h.latest())==1 and not p.exists()
    h.db.close()


def test_exclusive_creation_race(tmp_path):
    from dunn.files import move
    src,dst=tmp_path/'src.txt',tmp_path/'dst.txt'
    src.write_text('Fiction')
    dst.write_text('Protected')
    with patch('os.path.lexists',return_value=False),pytest.raises(FileExistsError):
        move(src,dst,identity(src))
    assert dst.read_text()=='Protected' and src.read_text()=='Fiction'


def test_duplicate_edits(tmp_path):
    rows=[Row(tmp_path/f'{i}.txt','token',stem,'Ready') for i,stem in enumerate(['New','new'])]
    assert not validate(rows)
    assert all(r.status=='Duplicate name' for r in rows)


@pytest.fixture(scope='module')
def desktop(tmp_path_factory):
    with pytest.MonkeyPatch.context() as env:
        env.setenv('LOCALAPPDATA',str(tmp_path_factory.mktemp('desktop')))
        window=App()
        window.withdraw()
        yield window
        window.close()


@pytest.fixture
def app(desktop):
    desktop.rows=[]
    desktop.visible=[]
    desktop.reset_filters()
    return desktop


def test_pages(app,tmp_path):
    app.rows=[Row(tmp_path/f'{i}.txt','token',f'Name{i}','Ready') for i in range(847)]
    app.rows[-1].token=None
    app.rows[-1].status='Unreadable file'
    app.render()
    app.slots[0][2].insert('end','Custom')
    app.select('page')
    assert sum(r.selected for r in app.rows)==50
    for page in range(17):
        app.navigate(page)
        assert app.visible[0].path.name==f'{page*50}.txt'
        assert len(app.slots)==50
    assert len(app.visible)==47
    app.select('page')
    assert sum(r.selected for r in app.rows)==96
    app.search.insert(0,'Custom')
    app.filter_changed()
    assert len(app.visible)==1 and app.slots[0][0].get()
    app.select('none')
    app.select('all')
    assert sum(r.selected for r in app.rows)==1
    app.reset_filters()
    assert app.slots[0][2].get()=='Name0Custom'
    app.select('all')
    assert sum(r.selected for r in app.rows)==846
    app.kind.set('PDF')
    app.filter_changed()
    assert not app.visible
    app.kind.set('TXT')
    app.filter_changed()
    assert len(app.visible)==50
    app.state_filter.set('Issues')
    app.filter_changed()
    assert app.visible==[app.rows[-1]]
    with patch('tkinter.messagebox.askyesno',return_value=False) as prompt:
        app.apply()
        assert '846 selected files are hidden' in prompt.call_args.args[1]
        assert not app.busy


def test_partial_failure(app,tmp_path):
    for name in ['one','two']:
        p=tmp_path/(name+'.txt')
        p.write_text(name)
        app.rows.append(Row(p,identity(p),'New'+name,'Ready',True))
    (tmp_path/'Newone.txt').write_text('occupied')
    app.render()
    with patch('tkinter.messagebox.askyesno',return_value=True):
        app.apply()
        finish(app)
        assert (app.good,app.done,app.total)==(1,2,2)
        assert app.rows[0].status=='Name taken'
        assert (tmp_path/'Newone.txt').read_text()=='occupied'
        app.undo()
        finish(app)
        assert (tmp_path/'two.txt').read_text()=='two'


def test_review_navigation_and_history(app,tmp_path):
    app.show('Review')
    p=tmp_path/'proposal.docx'
    p.write_text('fiction')
    app.rows=[Row(p,identity(p),'Proposal','Ready')]
    app.render()
    app.slots[0][2].insert('end','_edited')
    app.select('page')
    app.open_history()
    assert app.screen=='History'
    app.workspace()
    assert app.screen=='Review'
    assert app.slots[0][2].get()=='Proposal_edited'
    assert app.slots[0][0].get()
    with patch('tkinter.messagebox.askyesno',return_value=True):
        app.apply()
        finish(app)
        assert app.screen=='Results'
        app.open_history()
        assert 'Proposal_edited.docx' in app.log.get('1.0','end')
        assert app.undo_button.cget('state')=='normal'
        app.undo()
        finish(app)
        assert app.screen=='Results'
        assert p.read_text()=='fiction'
        app.open_history()
        assert 'Restored' in app.log.get('1.0','end')
        assert app.undo_button.cget('state')=='disabled'
        app.workspace()


def test_legacy_database_and_latest_only(tmp_path):
    import sqlite3
    db=tmp_path/'old.sqlite'
    src=tmp_path/'original.pdf'
    dst=tmp_path/'already-renamed.pdf'
    dst.write_text('earlier batch')
    conn=sqlite3.connect(db)
    conn.execute('CREATE TABLE moves(id INTEGER PRIMARY KEY,batch TEXT,src TEXT,dst TEXT,token TEXT,state TEXT)')
    conn.execute("INSERT INTO moves VALUES(1,'legacy',?,?,?,'done')",(str(src),str(dst),identity(dst)))
    conn.commit()
    conn.close()
    h=History(db)
    old=h.latest()[0]
    assert h.batches()[0][2] is None
    for i in range(4):
        f=tmp_path/f'File_{i}.txt'
        f.write_text('fiction')
        h.rename(f'batch-{i}',f,identity(f),f'New_{i}')
    assert h.batches(1,3)[-1][0]=='legacy'
    assert h.batches()[0][2]
    with pytest.raises(Skip,match='History changed'):
        h.undo(old)
    assert dst.exists() and not src.exists()
    assert h.latest_batch()=='batch-3'
    h.undo(h.latest()[0])
    assert h.latest_batch()=='batch-2'
    assert h.details('batch-3')[0][2]=='undone'
    h.db.close()


def test_history_paged_detail_and_failure(tmp_path):
    h=History(tmp_path/'db')
    for i in range(51):
        f=tmp_path/f'File_{i}.txt'
        f.write_text('fiction')
        h.rename('large',f,identity(f),f'Title_{i}')
    f=tmp_path/'extra.txt'
    f.write_text('protected')
    with pytest.raises(Skip):
        h.rename('large',f,identity(f),'Title_0')
    assert len(h.details('large'))==50
    assert [s for _,_,s in h.details('large',1)]==['done','failed']
    assert h.batches()[0][3:]==(51,0,1)
    h.db.close()
