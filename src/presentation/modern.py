import os
import customtkinter as ctk
import tkinter as tk
from tkinter import ttk, messagebox
from pathlib import Path
from threading import Thread
from queue import Queue, Empty
from urllib.request import urlopen
from io import BytesIO
from PIL import Image, ImageTk, ImageOps
from src.services.demo_service import seed_demo
from src.services.flight_service import search_flights

ROOT=Path(__file__).resolve().parents[2]
BG='#e5eff1'; INK='#143548'; ACCENT='#008b87'

class ModernMixin:
    def button(self,parent,text,action):
        # Match the immediate container, not the photograph behind it.
        if isinstance(parent, ctk.CTkFrame):
            surface = parent.cget('fg_color')
        else:
            surface = parent.cget('bg')
        return ctk.CTkButton(parent, text=text, command=lambda:self.safe(action),
                             bg_color=surface, fg_color=ACCENT,
                             hover_color='#006e70', text_color='white',
                             corner_radius=14, height=44,
                             font=('Segoe UI',13,'bold'))

    def heading(self,title,subtitle):
        for child in self.content.winfo_children(): child.destroy()
        from src.presentation.backgrounds import background
        page = 'flights' if title.startswith('Encuentra') else 'packages' if title.startswith('Explora') else 'admin' if self.service.account.role=='admin' else 'dashboard'
        background(self.content,page)
        tk.Label(self.content,text=title,bg=BG,fg=INK,font=('Segoe UI',25,'bold')).pack(anchor='w')
        tk.Label(self.content,text=subtitle,bg=BG,fg='#52717e',font=('Segoe UI',11)).pack(anchor='w',pady=(0,15))

    def hero(self,parent):
        canvas=tk.Canvas(parent,height=220,highlightthickness=0,bg=INK); canvas.pack(fill='x')
        image=Image.open(ROOT/'assets/hero.jpg')
        def render(im):
            if not canvas.winfo_exists(): return
            width=max(1,canvas.winfo_width()); height=220
            canvas.photo=ImageTk.PhotoImage(ImageOps.fit(im,(width,height)))
            canvas.delete('all'); canvas.create_image(0,0,anchor='nw',image=canvas.photo)
            from src.presentation.glass import glass_image
            patch=glass_image(ImageOps.fit(im,(width,height)),(0,0,min(width,440),height),20,65)
            dark=Image.new('RGBA',patch.size,(10,42,58,150)); dark.putalpha(patch.getchannel('A').point(lambda a:int(a*.65)))
            patch=Image.alpha_composite(patch,dark); canvas.glass_photo=ImageTk.PhotoImage(patch); canvas.create_image(0,0,anchor='nw',image=canvas.glass_photo)
            canvas.create_text(25,40,anchor='nw',text='TU PRÓXIMO DESTINO',fill='#83e0d5',font=('Segoe UI',11,'bold'))
            canvas.create_text(25,75,anchor='nw',text='El mundo te espera.',fill='white',font=('Segoe UI',25,'bold'))
            canvas.create_text(25,140,anchor='nw',text='Descubre nuevas rutas y vive tu aventura.',fill='white',font=('Segoe UI',12))
        canvas.bind('<Configure>',lambda event:render(image))
        render(image)
        url=os.getenv('TRAVEL_HERO_URL','') or 'https://images.unsplash.com/photo-1436491865332-7a61a109cc05?w=1400&q=85'
        if url.startswith('https://'):
            queue=Queue()
            def fetch():
                try:
                    with urlopen(url,timeout=8) as response: data=response.read(5000001)
                    if len(data)>5000000: return
                    im=Image.open(BytesIO(data)); im.thumbnail((1600,800)); queue.put(im.copy())
                except Exception: pass
            worker=Thread(target=fetch,daemon=True); worker.start()
            def poll():
                if not canvas.winfo_exists(): return
                try:
                    nonlocal image
                    image=queue.get_nowait(); render(image)
                except Empty:
                    if worker.is_alive(): canvas.after(150,poll)
            canvas.after(150,poll)

    def home(self):
        self.heading('Hola, '+self.service.account.name,'Viajes Aventura Saavedra  /  Inicio')
        self.hero(self.content)
        bar=tk.Frame(self.content,bg=BG); bar.pack(anchor='w',pady=15)
        self.button(bar,'Explorar paquetes',self.offers).pack(side='left',padx=(0,8))
        self.button(bar,'Buscar vuelos',self.flights).pack(side='left')
        if self.service.account.role=='admin':
            self.button(bar,'Cargar datos iniciales',self.load_demo).pack(side='right')
            metrics=[('Destinos',len(self.service.destinations())),('Paquetes',len(self.service.packages())),('Reservas',len(self.service.reservations()))]
        else: metrics=[('Salidas disponibles',len(self.service.offers())),('Mis reservas',len(self.service.reservations()))]
        cards=tk.Frame(self.content,bg=BG); cards.pack(fill='x')
        for label,value in metrics:
            card=ctk.CTkFrame(cards,fg_color='#e5eff1',corner_radius=18); card.pack(side='left',fill='both',expand=True,padx=(0,10))
            tk.Label(card,text=label,bg='#e5eff1',fg='#52717e').pack(anchor='w',padx=20,pady=(15,0)); tk.Label(card,text=value,bg='#e5eff1',fg=INK,font=('Segoe UI',28,'bold')).pack(anchor='w',padx=20,pady=(0,15))

    def load_demo(self):
        if messagebox.askyesno('Datos de ejemplo','¿Crear destinos y paquetes ficticios para la demostración?'):
            seed_demo(self.service); self.home()

    def flights(self):
        from src.services.flight_offers import FlightOffers
        from datetime import datetime
        self.heading('Encuentra tu próximo vuelo','Consulta y reserva de vuelos en un solo lugar')
        service=FlightOffers(self.service); admin=self.service.account.role=='admin'
        bar=tk.Frame(self.content,bg='#e5eff1',padx=18,pady=18); bar.pack(fill='x')
        entries=[]
        for label,value in [('Origen IATA','SCL'),('Destino IATA','EZE')]:
            f=tk.Frame(bar,bg='#e5eff1'); f.pack(side='left',padx=8); tk.Label(f,text=label,bg='#e5eff1',fg=INK).pack(anchor='w'); e=ttk.Entry(f,width=10); e.insert(0,value); e.pack(); entries.append(e)
        status=tk.Label(self.content,text='Ofertas locales disponibles',bg=BG,fg=INK,wraplength=700); status.pack(anchor='w',pady=12)
        canvas=tk.Canvas(self.content,bg=BG,highlightthickness=0); canvas.pack(side='left',fill='both',expand=True)
        scroll=ttk.Scrollbar(self.content,command=canvas.yview); scroll.pack(side='right',fill='y'); canvas.configure(yscrollcommand=scroll.set)
        results=tk.Frame(canvas,bg=BG); window=canvas.create_window((0,0),window=results,anchor='nw'); results.bind('<Configure>',lambda e:canvas.configure(scrollregion=canvas.bbox('all'))); canvas.bind('<Configure>',lambda e:canvas.itemconfigure(window,width=e.width))
        from src.presentation.backgrounds import canvas_background
        canvas_background(canvas,'flights')
        def reserve(row):
            data=self.form('Reserva de vuelo',[('Cantidad de pasajeros','1')])
            if not data:return
            count=int(data[0])
            if not 1<=count<=row[8]:raise ValueError('Cupos insuficientes.')
            people=[]
            for i in range(count):
                person=self.form(f'Pasajero {i+1}',[('Nombre',''),('Documento','')])
                if not person:return
                people.append(person)
            if messagebox.askyesno('Confirmar',f'Total: $ {row[7]*count:,.0f} CLP. Sin pagos ni emisión de pasajes.'):
                service.reserve(row[0],people); messagebox.showinfo('Reserva','Reserva registrada.'); show()
        def edit(row):
            capacity=self.service.repo.query('SELECT capacity FROM flight_offers WHERE id=?',(row[0],))[0][0]
            data=self.form('Editar oferta',[('Precio CLP',row[7]),('Capacidad total',capacity),('Activa (1 / 0)',row[10])])
            if data:
                if data[2] not in ('0','1'):raise ValueError('Estado inválido.')
                service.edit(row[0],data[0],int(data[1]),data[2]=='1'); show()
        def show(route=None):
            for child in results.winfo_children():child.destroy()
            rows=service.offers()
            if route:rows=[r for r in rows if tuple(r[3:5])==route]
            if not admin:rows=[r for r in rows if r[10] and r[8]>0 and datetime.fromisoformat(r[5])>datetime.now()]
            for row in rows:
                card=tk.Frame(results,bg='#e5eff1',padx=20,pady=16,highlightbackground='#dce8eb',highlightthickness=1); card.pack(fill='x',pady=6,padx=2)
                tk.Label(card,text=f'{row[1]}  ·  {row[2]}',bg='#e5eff1',fg=INK,font=('Segoe UI',13,'bold')).pack(anchor='w')
                tk.Label(card,text=f'{row[3]}  →  {row[4]}',bg='#e5eff1',fg=INK,font=('Segoe UI',24,'bold')).pack(anchor='w')
                tk.Label(card,text=f'{row[5].replace("T"," ")}  —  {row[6].replace("T"," ")}',bg='#e5eff1',fg='#52717e').pack(anchor='w')
                tk.Label(card,text=f'{row[9]} · Horario UTC si procede de API · {row[8]} cupos · '+('Activa' if row[10] else 'Retirada'),bg='#e5eff1',fg='#52717e',wraplength=650).pack(anchor='w')
                bottom=tk.Frame(card,bg='#e5eff1'); bottom.pack(fill='x',pady=(8,0))
                tk.Label(bottom,text=f'$ {row[7]:,.0f} CLP',bg='#e5eff1',fg=ACCENT,font=('Segoe UI',16,'bold')).pack(side='left')
                self.button(bottom,'Editar oferta' if admin else 'Reservar vuelo',lambda r=row:edit(r) if admin else reserve(r)).pack(side='right')
            if not rows:tk.Label(results,text='No hay ofertas para mostrar. Busca una ruta o consulta al administrador.',bg=BG,fg=INK).pack(pady=30)
        def run():
            route=tuple(e.get().strip().upper() for e in entries); status.config(text='Consultando…'); button.configure(state='disabled'); q=Queue()
            def worker():
                try:q.put(search_flights(*route))
                except ValueError as exc:q.put((str(exc),[]))
                except Exception:q.put(('No se pudo consultar la ruta.',[]))
            Thread(target=worker,daemon=True).start()
            def poll():
                if not canvas.winfo_exists():return
                try:text,rows=q.get_nowait()
                except Empty:canvas.after(100,poll);return
                button.configure(state='normal')
                def finish():
                    if text.startswith('Datos consultados'):service.sync_observations(*route,rows)
                    status.config(text=text+''); show(route)
                self.safe(finish)
            canvas.after(100,poll)
        button=self.button(bar,'Buscar y reservar',run); button.pack(side='left',padx=10)
        self.button(bar,'Ver todos',lambda:show()).pack(side='left',padx=4)
        if admin:self.button(bar,'Nuevo vuelo',self.publish_flight).pack(side='left')
        show()
