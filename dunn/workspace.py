"""Dunn workspace screens. All widget changes run on the Tk thread."""
import queue
import threading
import tkinter as tk
from pathlib import Path
import customtkinter as ui

from .setup_ai import guide, detect
from .theme import (WALNUT, PAPER, INK, MUTED, LINE, TINT, GREEN, ERROR,
                    button, compact, font, frame, icon, label, mark, rule)


def probe(output):
    output.put(detect()=='ready')


def file_count(n):
    return '1 file' if n==1 else f'{n} files'


class Workspace:
    def build(self):
        self.screen='Folder'
        self.previous='Folder'
        self.report_action=None
        self.selected_batch=None
        self.batch_page=self.detail_page=0
        self.failed=None
        self.done=self.total=self.good=0
        self.header=frame(self)
        self.header.pack(fill='x',padx=30)
        mark(self.header,'logo',31).pack(side='left')
        label(self.header,'dunn',25,True).pack(side='left',padx=(8,24))
        rule(self.header,True,side='left',pady=16)
        self.tabs=[]
        for title,command in [('Workspace',self.workspace),('History',self.open_history)]:
            container=frame(self.header)
            container.pack(side='left',padx=(24,0))
            tab=button(container,title,command,'link',size=16,height=51)
            tab.pack()
            underline=ui.CTkFrame(container,height=3,width=4,corner_radius=0)
            underline.pack(fill='x')
            self.tabs.append((tab,underline))
        self.connection=label(self.header,'Checking local AI…',14,color=MUTED,compound='left',padx=6)
        self.connection.pack(side='right')
        rule(self)
        self.main=frame(self)
        self.main.pack(fill='both',expand=True,padx=32,pady=(18,16))
        self.crumb=label(self.main,'',13,color=MUTED)
        self.crumb.pack(anchor='w')
        title=frame(self.main)
        title.pack(fill='x',pady=(4,14))
        self.heading=label(title,'',27,True)
        self.heading.pack(side='left')
        self.change=button(title,'Change folder',self.choose,width=145,image=icon('folder',17))
        self.strip=ui.CTkFrame(self.main,fg_color=PAPER,corner_radius=8,border_width=1,border_color=LINE)
        self.strip.pack(fill='x')
        self.strip_icon=mark(self.strip,'file',20)
        self.strip_icon.pack(side='left',padx=(15,10),pady=11)
        self.location=label(self.strip,'',15)
        self.location.pack(side='left')
        self.quantity=label(self.strip,'',13,color=MUTED)
        self.quantity.pack(side='right',padx=16)
        rule(self.main,pady=(20,0))
        self.footer=frame(self.main)
        self.footer.pack(side='bottom',fill='x',pady=(15,0))
        rule(self.main,side='bottom')
        self.area=frame(self.main)
        self.area.pack(fill='both',expand=True,pady=17)
        self.rail=frame(self.area,width=209)
        self.rail.pack_propagate(False)
        self.divider=tk.Frame(self.area,bg=LINE,width=1)
        self.stage=frame(self.area)
        self.stage.pack(side='right',fill='both',expand=True)
        self.views={}
        for key in ('Folder','Running','Review','Results','History'):
            self.views[key]=frame(self.stage)
        self.build_folder()
        self.build_running()
        self.build_review()
        self.build_results()
        self.build_history()
        self.show('Folder')
        self.probes=queue.Queue()
        self.check_connection()

    def check_connection(self):
        threading.Thread(target=probe,args=(self.probes,),daemon=True).start()
        self.after(200,self.receive_connection)

    def receive_connection(self):
        try:
            ready=self.probes.get_nowait()
        except queue.Empty:
            self.after(300,self.receive_connection)
            return
        self.connection.configure(text='  Local AI ready' if ready else 'Local AI unavailable',
                                  text_color=INK if ready else ERROR,
                                  image=icon('connection',19) if ready else None)
        self.after(15000,self.check_connection)

    def build_folder(self):
        view=self.views['Folder']
        border=ui.CTkFrame(view,fg_color=PAPER,border_color=LINE,border_width=1,corner_radius=10)
        border.pack(expand=True,fill='both')
        inner=frame(border)
        inner.place(relx=.5,rely=.5,anchor='center')
        mark(inner,'folder',48).pack(pady=(0,10))
        self.folder_title=label(inner,'Choose a folder',21,True)
        self.folder_title.pack()
        self.folder_hint=label(inner,'',14,color=MUTED,justify='center',wraplength=420)
        self.folder_hint.pack(pady=(8,17))
        self.pick=button(inner,'Select folder',self.choose,'primary',width=145,height=39)
        self.pick.pack()

    def build_running(self):
        view=self.views['Running']
        self.activity=label(view,'',20,True)
        self.activity.pack(anchor='w')
        self.progress=ui.CTkProgressBar(view,height=6,fg_color=LINE,progress_color=WALNUT)
        self.progress.pack(fill='x',pady=15)
        self.status=label(view,'',14,color=MUTED)
        self.status.pack(anchor='w',pady=(0,12))
        self.recent=self.detail_lines(view)

    def detail_lines(self,view):
        labels=[]
        for _ in range(4):
            rule(view)
            line=frame(view)
            line.pack(fill='x',pady=8)
            name=label(line,'',14,anchor='w',compound='left')
            name.pack(side='left')
            status=label(line,'',13,color=MUTED)
            status.pack(side='right')
            labels.append((name,status))
        return labels

    def build_review(self):
        view=self.views['Review']
        head=frame(view)
        head.pack(fill='x')
        self.review_heading=label(head,'Proposed changes',19,True)
        self.review_heading.pack(side='left')
        self.review_count=label(head,'',13,color=MUTED)
        self.review_count.pack(side='left',padx=12)
        self.summary=label(head,'',13,color=MUTED)
        self.summary.pack(side='right')
        tools=frame(view)
        tools.pack(fill='x',pady=(10,5))
        self.search=ui.CTkEntry(tools,placeholder_text='Search files',width=135,
                 height=33,font=font(13),border_width=1,border_color=LINE,fg_color=PAPER,text_color=INK)
        self.search.pack(side='left',expand=True,fill='x')
        self.search.bind('<KeyRelease>',self.filter_changed)
        def menu(values,width):
            control=ui.CTkOptionMenu(tools,values=values,width=width,command=self.filter_changed,
                height=33,font=font(13),fg_color=TINT,text_color=INK,button_color=TINT,
                button_hover_color=LINE,dropdown_fg_color=PAPER,dropdown_hover_color=TINT,
                dropdown_text_color=INK,dynamic_resizing=False)
            control.pack(side='left',padx=(7,0))
            return control
        self.kind=menu(['All types','PDF','DOCX','TXT'],105)
        self.state_filter=menu(['All statuses','Ready','Selected','Issues','Renamed','Restored'],119)
        button(tools,'Clear filters',self.reset_filters,'link',width=86).pack(side='left',padx=(5,0))
        choices=frame(view)
        choices.pack(fill='x',pady=(0,5))
        for text,scope in [('Select all matches','all'),('Select current page','page'),('Deselect all','none')]:
            button(choices,text,lambda s=scope:self.select(s),'link').pack(side='left',padx=(0,14))
        self.page_text=label(choices,'',12,color=MUTED)
        self.page_text.pack(side='right')
        nav=frame(view)
        nav.pack(fill='x',side='bottom',pady=(9,0))
        def pager(text,command):
            b=button(nav,text,command,'outline',width=33,height=29,size=13)
            b.pack(side='left',padx=(0,5))
            return b
        self.first=pager('First',lambda:self.navigate(0))
        self.prev=pager('‹',lambda:self.navigate(self.page-1))
        self.numbers=[pager('',lambda j=i:self.navigate(self.offset+j)) for i in range(5)]
        self.next=pager('›',lambda:self.navigate(self.page+1))
        self.last=pager('Last',lambda:self.navigate(self.pages-1))
        self.page_info=label(nav,'',13,color=MUTED)
        self.page_info.pack(side='right')
        self.table=ui.CTkScrollableFrame(view,fg_color=PAPER,border_width=1,border_color=LINE,
              corner_radius=8,scrollbar_button_color='#D5D1CF',scrollbar_button_hover_color='#AFA6A1')
        self.table.pack(fill='both',expand=True)
        for i,(text,weight) in enumerate([('',0),('Original name',4),('',0),('New name',5),('Type',0),('Status',0)]):
            self.table.grid_columnconfigure(i,weight=weight)
            label(self.table,text,13,True,anchor='w',fg_color=TINT,height=34).grid(
                row=0,column=i,sticky='ew')
        self.empty=label(self.table,'No files match this view.',14,color=MUTED)
        self.apply_button=button(self.footer,'Approve & rename',self.apply,'primary',width=188)
        self.undo_button=button(self.footer,'Undo last batch',self.undo,'link',image=icon('undo',16))

    def new_slot(self):
        i=len(self.slots)
        box=ui.CTkCheckBox(self.table,text='',width=28,height=22,checkbox_width=17,checkbox_height=17,
            border_width=1,corner_radius=4,border_color='#898482',fg_color=WALNUT,
            hover_color='#795A4B',command=lambda:self.toggle(i))
        name=label(self.table,'',14,anchor='w',wraplength=165,justify='left')
        arrow=label(self.table,'→',18,color=MUTED,width=25)
        edit=ui.CTkEntry(self.table,width=150,font=font(14),height=29,fg_color=PAPER,
                           text_color=INK,border_color=PAPER,border_width=1,corner_radius=4)
        edit.bind('<FocusIn>',lambda e:edit.configure(border_color=WALNUT))
        edit.bind('<FocusOut>',lambda e:edit.configure(border_color=PAPER))
        ext=label(self.table,'',12,color=MUTED,width=54)
        status=label(self.table,'',12,wraplength=90,width=74)
        for col,w in enumerate([box,name,arrow,edit,ext,status]):
            w.grid(row=i*2+1,column=col,padx=(9,2) if col==0 else 0,pady=5,sticky='ew')
        line=tk.Frame(self.table,height=1,bg=LINE)
        line.grid(row=i*2+2,column=0,columnspan=6,sticky='ew')
        self.slots.append((box,name,edit,ext,status))
        self.extras.append((arrow,line))

    def build_results(self):
        view=self.views['Results']
        self.result_title=label(view,'',21,True,compound='left')
        self.result_title.pack(anchor='w')
        self.outcome=label(view,'',14,color=MUTED,wraplength=560,justify='left')
        self.outcome.pack(anchor='w',pady=(6,16))
        self.result_lines=self.detail_lines(view)
        self.explore=button(view,'Review all files  →',self.return_review,'link')
        self.explore.pack(anchor='w',pady=7)

    def update_lines(self,lines,rows,action):
        for index,(left,right) in enumerate(lines):
            if index>=len(rows):
                left.configure(text='',image=None)
                right.configure(text='')
                continue
            row=rows[index]
            ok=row.status in ('Ready','Renamed','Restored')
            name=row.stem+row.path.suffix if ok and action!='Analysis' else row.path.name
            left.configure(text='   '+compact(name,43),image=icon('check' if ok else 'file',17))
            right.configure(text='Name suggested' if row.status=='Ready' else compact(row.status,27),
                            text_color=MUTED if ok else ERROR)

    def build_history(self):
        view=self.views['History']
        top=frame(view)
        top.pack(fill='x',pady=(0,8))
        label(top,'Recent batches',18,True).pack(side='left')
        button(top,'Older  ›',lambda:self.browse(1),'link').pack(side='right')
        button(top,'‹  Newer',lambda:self.browse(-1),'link').pack(side='right',padx=14)
        self.batch_list=frame(view)
        self.batch_list.pack(fill='x')
        self.batch_title=label(view,'',14,True)
        self.batch_title.pack(anchor='w',pady=(13,5))
        controls=frame(view)
        controls.pack(side='bottom',fill='x',pady=(5,0))
        self.history_page=label(controls,'',13,color=MUTED)
        self.history_page.pack(side='left')
        button(controls,'Next  ›',lambda:self.detail_scroll(1),'link').pack(side='right')
        button(controls,'‹  Previous',lambda:self.detail_scroll(-1),'link').pack(side='right',padx=10)
        self.log=ui.CTkTextbox(view,fg_color=PAPER,text_color=INK,font=font(14),
                       border_color=LINE,border_width=1,wrap='none',corner_radius=7)
        self.log.pack(fill='both',expand=True)

    def browse(self,delta):
        page=max(self.batch_page+delta,0)
        if self.history.batches(page,3):
            self.batch_page=page
            self.show_batches()

    def show_batches(self):
        for widget in self.batch_list.winfo_children():
            widget.destroy()
        self.groups=self.history.batches(self.batch_page,3)
        for group in self.groups:
            key,src,date,done,undone,failed=group
            text='  ·  '.join(f'{n} {s}' for n,s in [(done,'renamed'),(undone,'restored'),(failed,'failed')] if n)
            b=button(self.batch_list,'',lambda k=key:self.select_batch(k),'link',height=34,anchor='w')
            b.configure(text='   '+compact(Path(src).parent.name or str(Path(src).parent),32)+
                          '      /      '+(date or 'Date unavailable')+'      /      '+text)
            b.pack(fill='x')
        self.select_batch(self.groups[0][0] if self.groups else None)

    def select_batch(self,key):
        self.selected_batch=key
        for group,b in zip(self.groups,self.batch_list.winfo_children()):
            active=group[0]==key
            b.configure(fg_color=TINT if active else PAPER,text_color=WALNUT if active else INK)
        self.detail_page=0
        self.detail_scroll(0)
        self.bottom()

    def detail_scroll(self,delta):
        page=max(0,self.detail_page+delta)
        key=self.selected_batch
        entries=self.history.details(key,page) if key else []
        if not entries and delta:
            return
        self.detail_page=page
        latest=key and self.history.latest_batch()==key
        title='No batches yet'
        if entries:
            title=compact(str(Path(entries[0][0]).parent),83)+('    ·    Latest reversible batch' if latest else '')
        self.batch_title.configure(text=title)
        names={'done':'Renamed','failed':'Failed','undone':'Restored'}
        rows=[('Original name','New name','Status')]
        rows.extend((Path(a).name,Path(b).name,names.get(s,s)) for a,b,s in entries)
        # Measure actual proportional glyphs. Long names remain horizontally scrollable.
        from tkinter.font import Font
        measure=Font(root=self,font=self.log._textbox.cget('font')).measure
        left,right=[max(measure('M'*20),max(measure(r[i]) for r in rows))+32 for i in (0,1)]
        self.log._textbox.configure(tabs=(left,left+right))
        text='\n\n'.join('\t'.join(row) for row in rows) if entries else ''
        self.log.configure(state='normal')
        self.log.delete('1.0','end')
        self.log.insert('1.0',text or 'Completed rename operations will appear here.')
        self.log.configure(state='disabled')
        self.log.yview_moveto(0)
        self.log._textbox.xview_moveto(0)
        count=sum(next(g[3:] for g in self.groups if g[0]==key)) if key else 0
        self.history_page.configure(text=f'{page*50+1}–{page*50+len(entries)} of {count}' if count else '')

    def open_history(self):
        if self.busy or self.screen=='History':
            return
        self.save()
        self.previous=self.screen
        self.batch_page=0
        self.show('History')

    def workspace(self):
        if not self.busy and self.screen=='History':
            self.show(self.previous)

    def return_review(self):
        self.show('Review')
        self.reset_filters()

    def show(self,screen):
        self.screen=screen
        history=screen=='History'
        for i,(tab,underline) in enumerate(self.tabs):
            underline.configure(fg_color=WALNUT if i==int(history) else PAPER)
            tab.configure(text_color=INK if i==int(history) else MUTED,
                          state='disabled' if self.busy else 'normal')
        self.change.pack_forget()
        if screen=='Review':
            self.change.pack(side='right')
        title={'Folder':'Rename documents','Analysis':'Analyzing documents','Review':'Rename documents',
               'Rename':'Renaming documents','Undo':'Restoring names','History':'History',
               'Results':'Undo complete' if self.report_action=='Undo' else 'Rename complete'}[screen]
        if screen=='Results' and self.failed:
            title='Operation interrupted'
        self.heading.configure(text=title)
        folder=Path(self.folder.get())
        self.crumb.configure(text='File Renamer    /    '+('History' if history else
            compact(folder.name,65) if self.folder.get() else 'Workspace'))
        self.strip_icon.configure(image=icon('clock' if history else 'folder' if self.folder.get() else 'file',20))
        self.location.configure(text='Recent changes on this computer' if history else
                compact(str(folder),76) if self.folder.get() else 'Give your documents meaningful names')
        self.quantity.configure(text='Local history' if history else file_count(len(self.rows)) if self.rows else '')
        for view in self.views.values():
            view.pack_forget()
        self.stage.pack_forget()
        self.rail.pack_forget()
        self.divider.pack_forget()
        if not history:
            self.plan()
            self.rail.pack(side='left',fill='y')
            self.divider.pack(side='left',fill='y',padx=(0,24))
        self.stage.pack(side='left',fill='both',expand=True)
        self.views['Running' if self.busy else screen].pack(fill='both',expand=True)
        if history:
            self.show_batches()
            return
        if screen=='Folder':
            picked=bool(self.folder.get())
            self.folder_title.configure(text=compact(folder.name,35) if picked else 'Choose a folder')
            self.folder_hint.configure(text='Dunn will read PDF, DOCX and TXT files in this folder.' if picked else
                'Dunn suggests names for PDF, DOCX and TXT files.\nYou review every change before renaming.')
            self.pick.configure(text='Analyze folder' if picked else 'Select folder',
                                command=self.analyze if picked else self.choose)
            if picked:
                self.change.pack(side='right')
        if screen=='Review':
            self.render()
        if self.busy:
            self.update_lines(self.recent,[],screen)
        self.bottom()

    def plan(self):
        for child in self.rail.winfo_children():
            child.destroy()
        label(self.rail,'Plan',19,True).pack(anchor='w',pady=(0,15))
        active={'Folder':0,'Analysis':1,'Review':2,'Rename':3,'Undo':3,'Results':4}[self.screen]
        undo=self.screen=='Undo' or (self.screen=='Results' and self.report_action=='Undo')
        for i,text in enumerate(['Read folder','Suggest names','Review changes','Restore names' if undo else 'Rename files']):
            row=frame(self.rail)
            row.pack(fill='x')
            disc=ui.CTkButton(row,width=26,height=26,corner_radius=13,font=font(13,True),
                    text_color_disabled=WALNUT,state='disabled',border_width=1,
                    border_color=WALNUT if i==active else '#C8C4C1',
                    text='✓' if i<active else str(i+1),fg_color='#E6DAD1' if i==active else TINT)
            disc.pack(side='left')
            label(row,text,14,i==active).pack(side='left',padx=10)
            gap=frame(self.rail)
            gap.pack(fill='x')
            gap.configure(height=32)
            gap.pack_propagate(False)
            if i<3:
                rule(gap,True,side='left',padx=(13,22))
            if i==active:
                hint=['Choose a folder','Analyzing locally','Awaiting approval','Working locally'][i]
                label(gap,hint,12,color=MUTED).pack(side='left',anchor='n',padx=0 if i<3 else 36)

    def bottom(self):
        for w in self.footer.winfo_children():
            if w in (self.apply_button,self.undo_button):
                w.pack_forget()
            else:
                w.destroy()
        def note(text):
            label(self.footer,text,13,color=MUTED,height=36).pack(side='left')
        def action(text,command,style='outline'):
            button(self.footer,text,command,style,width=122).pack(side='right',padx=(10,0))
        if self.busy:
            note('Your files stay unchanged during analysis.' if self.busy=='Analysis' else
                 'Keep Dunn open until this operation finishes.')
            action('Review suggestions' if self.busy=='Analysis' else 'View results',None)
            self.footer.winfo_children()[-1].configure(state='disabled')
        elif self.screen=='Folder':
            action('Local AI setup',lambda:guide(self))
            mark(self.footer,'lock',16).pack(side='left',padx=(0,7))
            note('Your documents stay on this computer.')
        elif self.screen=='Review':
            note('Click a suggested name to edit it. Extensions stay the same.')
            self.apply_button.pack(side='right')
            action('Cancel',self.reset_folder)
        elif self.blocked:
            note('Restart Dunn to reconcile the journal.')
        else:
            latest=self.history.latest_batch()
            if self.screen=='Results':
                action('New folder',self.reset_folder,'primary')
                action('View history',self.open_history)
                if self.report_action=='Rename' and self.good:
                    self.undo_button.pack(side='left')
            elif self.screen=='History':
                note('Only the latest outstanding batch can be undone.')
                self.undo_button.configure(state='normal' if latest and self.selected_batch==latest else 'disabled')
                self.undo_button.pack(side='right')
