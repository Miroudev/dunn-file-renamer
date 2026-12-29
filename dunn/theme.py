"""Shared Dunn desktop palette, type scale and line icons."""
from functools import lru_cache
import tkinter as tk
import customtkinter as ui
from PIL import Image, ImageDraw

WALNUT = '#50372C'
PAPER = '#FDFCFC'
INK = '#161414'
MUTED = '#605C5A'
LINE = '#E4E1DF'
TINT = '#F2F0EF'
GREEN = '#387748'
ERROR = '#A23A31'


def font(size=14, bold=False):
    return ('Segoe UI Semibold' if bold else 'Segoe UI', size)


def frame(parent, **options):
    return ui.CTkFrame(parent, fg_color=PAPER, corner_radius=0, **options)


def label(parent, text='', size=14, bold=False, color=INK, **options):
    return ui.CTkLabel(parent,text=text,font=font(size,bold),text_color=color,
                       height=options.pop('height',22),**options)


def rule(parent, vertical=False, **pack):
    widget=tk.Frame(parent,bg=LINE,height=1,width=1)
    widget.pack(fill='y' if vertical else 'x',**pack)


def button(parent,text,command,style='outline',**options):
    primary=style=='primary'
    link=style=='link'
    return ui.CTkButton(parent,text=text,command=command,
        font=font(options.pop('size',13 if link else 14),primary),
        height=options.pop('height',28 if link else 36),width=options.pop('width',42),
        fg_color=WALNUT if primary else PAPER,hover_color='#39251C' if primary else TINT,
        border_width=1 if style=='outline' else 0,border_color='#D7D3D1',
        text_color='white' if primary else WALNUT if link else INK,
        text_color_disabled='#C7BBB4' if primary else '#A39D99',corner_radius=7,**options)


@lru_cache(None)
def icon(name,size=20):
    # Draw at high resolution so thin strokes stay smooth on scaled Windows displays.
    im=Image.new('RGBA',(144,144))
    d=ImageDraw.Draw(im)
    def line(points, color=WALNUT, width=9):
        d.line(points,fill=color,width=width,joint='curve')
    if name=='logo':
        line([(37,20),(46,55)],width=14)
        line([(105,20),(97,55)],width=14)
        d.rounded_rectangle((4,52,139,117),radius=31,fill=PAPER,outline=INK,width=9)
        for x in [31,88]:
            line([(x,84),(x+25,84)],width=10)
    elif name=='folder':
        line([(12,113),(12,31),(55,31),(69,47),(131,47),(131,115),(12,115)],width=7)
        line([(12,64),(131,64)],width=7)
    elif name=='file':
        line([(27,130),(27,12),(85,12),(118,45),(118,130),(27,130)])
        line([(84,12),(84,46),(114,46)])
        for y in [74,99]:
            line([(47,y),(93,y)],width=8)
    elif name=='connection':
        for radius in [74,47]:
            d.arc((72-radius,108-radius,72+radius,108+radius),218,322,fill='#48A438',width=14)
        d.ellipse((60,91,84,115),fill='#48A438')
    elif name=='lock':
        d.rounded_rectangle((23,61,120,132),radius=10,outline=WALNUT,width=10)
        d.arc((42,11,102,100),180,360,fill=WALNUT,width=10)
        line([(72,86),(72,106)])
    elif name=='check':
        line([(23,73),(56,103),(123,32)],GREEN,13)
    elif name=='clock':
        d.ellipse((11,11,133,133),outline=WALNUT,width=9)
        line([(72,35),(72,74),(96,90)])
    elif name=='undo':
        line([(49,20),(14,56),(49,91)])
        line([(15,56),(85,56)])
        d.arc((47,51,128,131),270,380,fill=WALNUT,width=10)
    return ui.CTkImage(light_image=im,dark_image=im,size=(size,size))


def mark(parent,name,size=20):
    return label(parent,image=icon(name,size),width=size,height=size)


def compact(text,limit):
    if len(text)<=limit:
        return text
    return text[:limit//3]+'…'+text[-(limit-limit//3-1):]
