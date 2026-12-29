import os
import queue
import sqlite3
import threading
from pathlib import Path
from tkinter import filedialog, messagebox

import customtkinter as ui
from .files import History
from .jobs import change_files, inspect_folder
from .review import PAGE_SIZE, Row, validate

from .workspace import Workspace, file_count
from .theme import PAPER, WALNUT, ERROR, GREEN, TINT, MUTED, icon
ui.set_appearance_mode('light')


class App(Workspace,ui.CTk):
    def __init__(self):
        super().__init__(fg_color=PAPER)
        self.title('Dunn File Renamer')
        self.geometry('1100x715')
        self.minsize(966,595)
        directory = Path(os.environ['LOCALAPPDATA'])/'HelloMirou'/'Dunn'
        directory.mkdir(parents=True, exist_ok=True)
        self.database = directory/'history.sqlite'
        self.history = History(self.database)
        self.events = queue.Queue()
        self.rows = []
        self.page = 0
        self.visible = []
        self.slots = []
        self.busy = None
        self.blocked = False
        self.extras = []
        self.folder = ui.StringVar(value='')
        self.protocol('WM_DELETE_WINDOW', self.close)
        self.build()

    def close(self):
        if self.busy:
            messagebox.showinfo('Operation in progress','Please wait for the current operation to finish.')
            return
        self.history.db.close()
        self.destroy()
        icon.cache_clear()

    def save(self):
        for row,(box,_,entry,_,_) in zip(self.visible,self.slots):
            if row.eligible:
                row.stem = entry.get()
                row.selected = bool(box.get())

    def toggle(self,i):
        if self.busy:
            return
        self.save()
        if self.state_filter.get() == 'Selected':
            self.render()
        else:
            self.count()

    def count(self):
        total = sum(r.selected for r in self.rows)
        here = sum(r.selected for r in self.visible)
        self.summary.configure(text=f'{total} selected across pages   ·   {here} here')
        self.apply_button.configure(text=f'Approve & rename ({total})',state='normal' if total and not self.busy and not self.blocked else 'disabled')

    def matches(self):
        args = self.search.get(),self.kind.get(),self.state_filter.get()
        return [r for r in self.rows if r.matches(*args)]

    def render(self):
        results = self.matches()
        self.pages = max(1,(len(results)+PAGE_SIZE-1)//PAGE_SIZE)
        self.page = max(0,min(self.page,self.pages-1))
        start = self.page*PAGE_SIZE
        self.visible = results[start:start+PAGE_SIZE]
        while len(self.slots)<len(self.visible):
            self.new_slot()
        self.empty.grid_remove()
        if not self.visible:
            self.empty.grid(row=1,column=0,columnspan=6,pady=12)
        for i,slot in enumerate(self.slots):
            widgets=slot+self.extras[i]
            if i>=len(self.visible):
                for w in widgets:
                    w.grid_remove()
                continue
            row = self.visible[i]
            box,name,entry,ext,label = slot
            for w in widgets:
                w.grid()
            (box.select if row.selected else box.deselect)()
            name.configure(text=row.path.name)
            entry.configure(state='normal')
            entry.delete(0,'end')
            entry.insert(0,row.stem)
            state = 'normal' if row.eligible and not self.busy and not self.blocked else 'disabled'
            entry.configure(state=state)
            box.configure(state=state)
            ext.configure(text=row.path.suffix[:10])
            label.configure(text=row.status,text_color=MUTED if row.status=='Ready' else GREEN if row.status in ('Renamed','Restored') else ERROR)
        self.table._parent_canvas.yview_moveto(0)
        self.page_text.configure(text='1 match' if len(results)==1 else f'{len(results)} matches')
        self.review_count.configure(text='│   '+file_count(len(self.rows)))
        self.page_info.configure(text=f'Page {self.page+1} of {self.pages}   ·   50 per page')
        self.offset=max(0,min(self.pages-5,self.page-2))
        for j,b in enumerate(self.numbers):
            number=self.offset+j
            b.configure(text=str(number+1) if number<self.pages else '–',
                        fg_color=TINT if number==self.page else PAPER,
                        state='normal' if number<self.pages else 'disabled')
        for button,enabled in [(self.first,self.page>0),(self.prev,self.page>0),
                               (self.next,self.page+1<self.pages),(self.last,self.page+1<self.pages)]:
            button.configure(state='normal' if enabled and not self.busy else 'disabled')
        self.count()

    def navigate(self,page):
        if self.busy:
            return
        self.save()
        self.page=page
        self.render()

    def filter_changed(self,*_):
        self.navigate(0)

    def reset_filters(self):
        if not self.busy:
            if self.search.get():
                self.search.delete(0,'end')
            self.focus_set()
            self.kind.set('All types')
            self.state_filter.set('All statuses')
            self.navigate(0)

    def select(self,scope):
        if self.busy or self.blocked:
            return
        self.save()
        if scope=='none':
            for row in self.rows:
                row.selected=False
        else:
            for row in (self.matches() if scope=='all' else self.visible):
                if row.eligible:
                    row.selected=True
        self.render()

    def choose(self):
        if self.busy or self.blocked:
            return
        folder = filedialog.askdirectory(mustexist=True)
        if not folder:
            return
        if self.screen=='Review' and not self.confirm_discard():
            return
        self.rows.clear()
        self.visible.clear()
        self.folder.set(folder)
        self.show('Folder')

    def confirm_discard(self):
        return messagebox.askyesno('Leave review','Discard this review and its unsaved edits?',default='no')

    def reset_folder(self):
        if self.busy or self.blocked or (self.screen=='Review' and not self.confirm_discard()):
            return
        self.rows.clear()
        self.visible.clear()
        self.folder.set('')
        self.show('Folder')

    def analyze(self):
        if self.busy or self.blocked or not self.folder.get():
            return
        self.reset_filters()
        self.start('Analysis',inspect_folder,Path(self.folder.get()))

    def apply(self):
        if self.busy or self.blocked:
            return
        self.save()
        selected = [r for r in self.rows if r.selected and r.eligible]
        if not selected:
            return
        if not validate(selected):
            self.render()
            return messagebox.showwarning('Check names','Fix invalid or duplicate names first. Clear filters and choose Issues.')
        hidden = len(selected)-sum(r.selected for r in self.matches())
        path = selected[0].path.parent
        if not messagebox.askyesno('Confirm',f'Rename {len(selected)} selected files across all pages in\n{path}?\n\n'
                                   f'{hidden} selected files are hidden by filters.\nExisting files will never be overwritten.',
                                   default='no'):
            return
        self.targets = selected
        jobs = [(r.path,r.token,r.stem) for r in selected]
        self.start('Rename',change_files,self.database,jobs,False)

    def undo(self):
        if self.busy or self.blocked:
            return
        self.save()
        try:
            if self.screen=='History' and self.selected_batch!=self.history.latest_batch():
                return
            jobs = self.history.latest()
        except sqlite3.Error:
            return messagebox.showerror('History unavailable','Cannot read the journal. Restart Dunn.')
        if not jobs:
            return messagebox.showinfo('Undo','No changes to undo.')
        folder = Path(jobs[0][1]).parent
        if not messagebox.askyesno('Undo',f'Restore {len(jobs)} original names in\n{folder}?\n\n'
                                   'Undo applies to the last batch regardless of filters. The current review will be replaced.',
                                   default='no'):
            return
        self.rows = [Row(Path(dst),None,Path(src).stem,'Waiting') for _,src,dst,_ in jobs]
        self.visible.clear()
        self.folder.set(str(folder))
        self.reset_filters()
        self.targets = self.rows
        self.start('Undo',change_files,self.database,jobs,True)

    def start(self,action,worker,*args):
        self.busy = action
        self.failed = None
        self.done = self.good = 0
        self.total = 0 if action=='Analysis' else len(self.targets)
        self.progress.set(0)
        self.status.configure(text=f'{action} starting…')
        self.activity.configure(text={'Analysis':'Suggesting names','Rename':'Applying changes','Undo':'Restoring original names'}[action])
        self.show(action)
        threading.Thread(target=worker,args=(*args,self.events),daemon=True).start()
        self.after(35,self.poll)

    def poll(self):
        ended = False
        previous = self.done
        for _ in range(300):
            try:
                kind,*args = self.events.get_nowait()
            except queue.Empty:
                break
            if kind=='start':
                self.total=args[0]
            elif kind=='row':
                self.rows.append(Row(*args))
                self.done+=1
                self.good+=int(bool(args[1]))
            elif kind=='result':
                index,error=args
                row=self.targets[index]
                row.status=error or ('Renamed' if self.busy=='Rename' else 'Restored')
                row.selected=False
                self.done+=1
                self.good+=int(error is None)
            elif kind=='error':
                self.failed=args[0]
            elif kind=='end':
                ended=True
                break
        if previous!=self.done or ended or self.done==0:
            self.progress.set(self.done/max(1,self.total))
            label={'Analysis':'ready','Rename':'renamed','Undo':'restored'}[self.busy]
            issues = self.done-self.good
            stats=f'{self.busy}   {self.done}/{self.total}   •   {self.good} {label}   •   {issues} issue' + ('' if issues==1 else 's')
            self.status.configure(text=stats if not self.failed else f'{stats}   •   {self.failed}')
            self.quantity.configure(text=file_count(len(self.rows) if self.busy!="Analysis" else self.total))
            recent = self.rows if self.busy=='Analysis' else self.targets
            self.update_lines(self.recent,recent[max(0,self.done-4):self.done][::-1],self.busy)
        if not ended:
            self.after(50,self.poll)
            return
        action=self.busy
        self.busy=None
        self.blocked=bool(self.failed and action!='Analysis')
        if action=='Analysis':
            if self.failed or not self.rows:
                self.show('Folder')
                self.folder_hint.configure(text=self.failed or 'No files found. Choose a different folder.')
            else:
                self.show('Review')
            return
        self.report_action=action
        self.undo_button.configure(state='normal')
        self.result_title.configure(text=f'   {file_count(self.good)} {label}',image=icon('check' if not issues and not self.failed else 'file',23))
        skipped=sum(row.token is None for row in self.rows) if action=='Rename' else 0
        unselected=len(self.rows)-self.total-skipped
        details=f'{self.total} requested   ·   {unselected} unselected   ·   {skipped} skipped   ·   {issues} failed'
        self.outcome.configure(text=self.failed or details)
        successes=('Renamed','Restored')
        report=sorted(self.targets,key=lambda r:r.status in successes)
        if skipped:
            report=[r for r in self.rows if r.token is None]+report
        self.update_lines(self.result_lines,report,action)
        self.show('Results')


def main(setup=False):
    import msvcrt
    folder = Path(os.environ['LOCALAPPDATA'])/'HelloMirou'/'Dunn'
    folder.mkdir(parents=True,exist_ok=True)
    with (folder/'instance.lock').open('a+b') as lock:
        try:
            msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
        except OSError:
            return messagebox.showinfo('Dunn File Renamer','Dunn is already open or the journal is locked.')
        app=App()
        if setup:
            from .setup_ai import guide
            app.after(350,lambda:guide(app))
        app.mainloop()


if __name__ == '__main__':
    main()
