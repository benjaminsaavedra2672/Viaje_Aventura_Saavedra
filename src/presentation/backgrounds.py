from pathlib import Path
import tkinter as tk
from PIL import Image, ImageTk, ImageOps
ROOT=Path(__file__).resolve().parents[2]

def background(parent, name):
    path=ROOT/'assets'/f'{name}_background.jpg'
    try:
        with Image.open(path) as source: image=source.convert('RGB')
    except (OSError, ValueError): return
    label=tk.Label(parent,bd=0,highlightthickness=0)
    label.place(x=0,y=0,relwidth=1,relheight=1); label.lower()
    def resize(event):
        if not label.winfo_exists(): return
        parent.glass_source=ImageOps.fit(image,(max(1,event.width),max(1,event.height)))
        label.photo=ImageTk.PhotoImage(parent.glass_source)
        label.configure(image=label.photo)
    parent.bind('<Configure>',resize)
    parent.after_idle(lambda: resize(type('Size',(),{'width':parent.winfo_width(),'height':parent.winfo_height()})()) if label.winfo_exists() else None)


def canvas_background(canvas, name):
    try:
        with Image.open(ROOT/'assets'/f'{name}_background.jpg') as source: image=source.convert('RGB')
    except (OSError, ValueError): return
    def resize(event):
        canvas.bg_photo=ImageTk.PhotoImage(ImageOps.fit(image,(max(1,event.width),max(1,event.height))))
        canvas.delete('page_background')
        canvas.create_image(0,0,anchor='nw',image=canvas.bg_photo,tags='page_background')
        canvas.tag_lower('page_background')
    canvas.bind('<Configure>',resize,add='+')
