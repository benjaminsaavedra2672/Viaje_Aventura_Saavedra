import os
from pathlib import Path
import tkinter as tk
import customtkinter as ctk
from PIL import Image, ImageTk, ImageOps
from tkinter import ttk, messagebox, simpledialog
from src.persistence.connection import connect, initialize
from src.persistence.repository import Repository
from src.services.travel_service import TravelService

ROOT=Path(__file__).resolve().parents[1]

def load_config():
    path=ROOT/'.env'
    if path.exists():
        for line in path.read_text(encoding='utf-8').splitlines():
            if '=' in line and not line.lstrip().startswith('#'):
                key,value=line.split('=',1); os.environ.setdefault(key.strip(),value.strip())

from src.presentation.modern import ModernMixin

from src.presentation.flight_pages import FlightPages

class Application(ModernMixin, FlightPages):
    def __init__(self,root,service,engine):
        self.root,self.service,self.engine=root,service,engine
        root.title('Viajes Aventura | Gestión turística'); root.geometry('1280x800'); root.minsize(900,580); root.configure(fg_color='#e5eff1')
        style=ttk.Style(); style.theme_use('clam'); style.configure('Treeview',rowheight=34,font=('Segoe UI',10),background='#e5eff1',fieldbackground='#e5eff1'); style.configure('Treeview.Heading',font=('Segoe UI',10,'bold'),background='#c4dce2',relief='flat'); style.configure('TButton',font=('Segoe UI',10),padding=9); style.configure('TEntry',padding=7)
        self.login_screen()

    def clear(self):
        for child in self.root.winfo_children(): child.destroy()

    def safe(self,action):
        try: action()
        except ValueError as exc: messagebox.showerror('Revisa los datos',str(exc) if not str(exc).startswith(('invalid literal','Invalid isoformat')) else 'Revisa los números y las fechas (AAAA-MM-DD).')
        except Exception as exc:
            import traceback
            traceback.print_exc()
            messagebox.showerror('No se pudo completar',f'Error interno: {type(exc).__name__}. Revisa el detalle en la terminal de VS Code.')

    def form(self,title,fields):
        dialog=tk.Toplevel(self.root); dialog.title(title); dialog.configure(bg='white'); dialog.transient(self.root); dialog.grab_set(); dialog.resizable(False,False)
        values=[]; result=[]
        tk.Label(dialog,text=title,font=('Segoe UI',18,'bold'),bg='white',fg='#123247').pack(padx=28,pady=18)
        for label,default in fields:
            tk.Label(dialog,text=label,bg='white',anchor='w').pack(fill='x',padx=28)
            entry=ttk.Entry(dialog,width=58,show='*' if 'Contraseña' in label else ''); entry.insert(0,str(default)); entry.pack(padx=28,pady=(3,10)); values.append(entry)
        def submit():
            result.extend(e.get() for e in values); dialog.destroy()
        self.button(dialog,'Confirmar',submit).pack(pady=16); dialog.bind('<Return>',lambda event:submit()); dialog.wait_window(); return result or None

    def login_screen(self):
        self.clear(); self.service.logout()
        canvas=tk.Canvas(self.root,highlightthickness=0,bg='#123247'); canvas.pack(fill='both',expand=True)
        image=Image.open(ROOT/'assets/login_background.jpg')
        panel=ctk.CTkFrame(canvas,fg_color='#e5eff1',bg_color='#e5eff1',corner_radius=22,width=380)
        def resize(event):
            canvas.glass_source=ImageOps.fit(image,(max(1,event.width),max(1,event.height)))
            canvas.photo=ImageTk.PhotoImage(canvas.glass_source)
            canvas.delete('background'); canvas.create_image(0,0,image=canvas.photo,anchor='nw',tags='background'); canvas.tag_lower('background')
            canvas.delete('brand'); canvas.create_text(55,event.height*.36,anchor='nw',text='VIAJES\nAVENTURA',fill='white',font=('Segoe UI',38,'bold'),tags='brand')
            canvas.create_text(58,event.height*.60,anchor='nw',text='Tu próxima aventura comienza aquí.',fill='white',font=('Segoe UI',15),tags='brand')
            canvas.coords(window,event.width*.73,event.height*.5)
        window=canvas.create_window(0,0,window=panel); canvas.bind('<Configure>',resize)
        ctk.CTkLabel(panel,text='Bienvenido',font=('Segoe UI',30,'bold'),text_color='#143548').pack(anchor='w',padx=32,pady=(30,4))
        ctk.CTkLabel(panel,text='Accede a tu próxima aventura',text_color='#52717e').pack(anchor='w',padx=32,pady=(0,22))
        entries=[]
        for label in ('Correo electrónico','Contraseña'):
            ctk.CTkLabel(panel,text=label,text_color='#143548').pack(anchor='w',padx=32)
            e=ctk.CTkEntry(panel,width=310,height=44,corner_radius=12,show='*' if label=='Contraseña' else ''); e.pack(padx=32,pady=(4,14)); entries.append(e)
        def login():
            self.service.login(*(e.get() for e in entries))
            self.dashboard()
        self.button(panel,'Iniciar sesión',login).pack(fill='x',padx=32,pady=6)
        self.button(panel,'Crear cuenta de cliente',self.register).pack(fill='x',padx=32,pady=6)
        if not self.service.repo.query("SELECT id FROM users WHERE role='admin'"):
            self.button(panel,'Configurar administrador inicial',lambda:self.register('admin')).pack(fill='x',padx=32,pady=6)
        ctk.CTkLabel(panel,text='Motor de datos: '+self.engine.upper(),text_color='#52717e').pack(pady=(12,25))

    def register(self,role='client'):
        data=self.form('Crear cuenta',[('Nombre',''),('Correo electrónico',''),('Contraseña (mínimo 8 caracteres)','')])
        if data: self.service.create_account(*data,role=role); messagebox.showinfo('Cuenta','Cuenta creada correctamente.'); self.login_screen()

    def dashboard(self):
        self.clear(); sidebar=tk.Frame(self.root,bg='#123247',width=225); sidebar.pack(side='left',fill='y'); sidebar.pack_propagate(False)
        tk.Label(sidebar,text='VIAJES AVENTURA',font=('Segoe UI',14,'bold'),fg='white',bg='#123247').pack(pady=(30,8)); tk.Label(sidebar,text=self.service.account.name,fg='#a9d8d4',bg='#123247').pack(pady=(0,25))
        pages=[('Paquetes turísticos',self.offers),('Mis reservas' if self.service.account.role=='client' else 'Reservas y seguimiento',self.reservations)]
        if self.service.account.role=='admin': pages=[('Destinos',self.destinations),('Paquetes y salidas',self.packages),('Editar salidas',self.manage_departures)]+pages+[('Reporte de pasajeros',self.report)]
        pages=[('Inicio',self.home),('Vuelos y reservas',self.flights),('Historial de vuelos',self.flight_history)]+pages
        for label,action in pages: ctk.CTkButton(sidebar,text=label,command=lambda a=action:self.safe(a),bg_color='#123247',fg_color='#123247',hover_color='#287d80',text_color='white',anchor='w',height=36,corner_radius=10).pack(fill='x',padx=10,pady=3)
        ctk.CTkButton(sidebar,text='Cerrar sesión',command=self.login_screen,bg_color='#123247',fg_color='#123247',hover_color='#287d80',text_color='white',corner_radius=14,height=36).pack(side='bottom',pady=25)
        self.content=tk.Frame(self.root,bg='#e5eff1',padx=28,pady=24); self.content.pack(side='left',fill='both',expand=True); self.safe(pages[0][1])

    def table(self,title,columns,rows,actions=()):
        for child in self.content.winfo_children(): child.destroy()
        from src.presentation.backgrounds import background
        background(self.content,'reservations' if any(word in title.lower() for word in ('reserva','historial','seguimiento')) else 'admin')
        tk.Label(self.content,text=title,font=('Segoe UI',26,'bold'),bg='#e5eff1',fg='#123247').pack(anchor='w'); tk.Label(self.content,text=f'{len(rows)} registros  •  {self.engine.upper()}',bg='#e5eff1',fg='#52717e').pack(anchor='w',pady=(0,18))
        bar=tk.Frame(self.content,bg='#e5eff1'); bar.pack(anchor='w',pady=(0,12))
        for label,action in actions: self.button(bar,label,action).pack(side='left',padx=(0,6))
        frame=tk.Frame(self.content,bg='white'); frame.pack(fill='both',expand=True)
        self.tree=ttk.Treeview(frame,columns=list(range(len(columns))),show='headings',selectmode='browse'); self.tree.pack(side='left',fill='both',expand=True)
        scroll=ttk.Scrollbar(frame,command=self.tree.yview); scroll.pack(side='right',fill='y'); self.tree.configure(yscrollcommand=scroll.set)
        for i,label in enumerate(columns): self.tree.heading(i,text=label); self.tree.column(i,width=100,minwidth=55)
        self.rows=rows
        self.tree.tag_configure('even',background='#edf5f6'); self.tree.tag_configure('odd',background='#dcebef')
        for i,row in enumerate(rows): self.tree.insert('', 'end',iid=str(i),values=['—' if v is None else v for v in row],tags=('odd' if i%2 else 'even',))

    def selected(self):
        if not self.tree.selection(): raise ValueError('Selecciona un registro de la tabla.')
        return self.rows[int(self.tree.selection()[0])]

    def destinations(self):
        rows=[(*r[:4],'Activo' if r[4] else 'Retirado') for r in self.service.destinations()]
        def save(edit=False):
            row=self.selected() if edit else (None,'','','0'); data=self.form('Editar destino' if edit else 'Nuevo destino',list(zip(('Nombre','Ubicación / país','Costo por pasajero'),row[1:4])))
            if data: self.service.save_destination(*data,destination_id=row[0]); self.destinations()
        def retire():
            if messagebox.askyesno('Retirar','¿Retirar el destino seleccionado?'): self.service.retire(self.selected()[0]); self.destinations()
        self.table('Destinos',('ID','Nombre','Ubicación','Costo','Estado'),rows,[('Nuevo',save),('Editar',lambda:save(True)),('Retirar',retire)])

    def packages(self):
        def create():
            active=[f'{r[0]}: {r[1]}' for r in self.service.destinations() if r[4]]; messagebox.showinfo('Destinos activos','\n'.join(active) or 'No hay destinos activos.')
            data=self.form('Nuevo paquete',[('Nombre',''),('IDs de destinos en orden, separados por coma','')]);
            if data: self.service.create_package(data[0],[int(x) for x in data[1].split(',')]); self.packages()
        def publish():
            package_id=self.selected()[0]; data=self.form('Programar salida',[('Inicio (AAAA-MM-DD)',''),('Fin (AAAA-MM-DD)',''),('Cupos','3')]);
            if data: self.service.publish(package_id,data[0],data[1],int(data[2])); self.offers()
        def edit():
            row=self.selected()
            stops=self.service.repo.query('SELECT destination_id FROM package_destinations WHERE package_id=? ORDER BY stage_order',(row[0],))
            messagebox.showinfo('Destinos activos','\n'.join(f'{r[0]}: {r[1]}' for r in self.service.destinations() if r[4]))
            data=self.form('Editar paquete',[('Nombre',row[1]),('IDs de destinos en orden',','.join(str(r[0]) for r in stops))])
            if data: self.service.edit_package(row[0],data[0],[int(x) for x in data[1].split(',')]); self.packages()
        def remove():
            if messagebox.askyesno('Eliminar','¿Eliminar paquete sin salidas?'): self.service.remove_package(self.selected()[0]); self.packages()
        self.table('Paquetes turísticos',('ID','Nombre'),self.service.packages(),[('Nuevo paquete',create),('Editar paquete',edit),('Eliminar paquete',remove),('Programar salida',publish)])

    def manage_departures(self):
        from src.services.package_admin import PackageAdmin
        admin=PackageAdmin(self.service)
        def edit():
            row=self.selected(); data=self.form('Editar salida',[('Precio CLP',row[4]),('Capacidad total',self.service.repo.query('SELECT capacity FROM package_departures WHERE id=?',(row[0],))[0][0])])
            if data: admin.edit_departure(row[0],data[0],int(data[1])); self.manage_departures()
        def remove():
            if messagebox.askyesno('Eliminar','¿Eliminar salida sin reservas?'): admin.remove_departure(self.selected()[0]); self.manage_departures()
        self.table('Administrar salidas',('ID','Paquete','Inicio','Fin','Precio','Cupos libres'),self.service.offers(),[('Editar precio y cupos',edit),('Eliminar sin historial',remove)])

    def offers(self):
        def itinerary():
            rows=self.service.itinerary(self.selected()[0]); messagebox.showinfo('Itinerario','\n'.join(f'{r[0]}. {r[1]} · {r[2]} · {r[3]}' for r in rows))
        def reserve():
            row=self.selected(); data=self.form('Reservar pasajeros',[('Cantidad de pasajeros','1')]);
            if not data:return
            count=int(data[0]);
            if count<1 or count>row[5]:raise ValueError('Cantidad superior a los cupos disponibles o inválida.')
            people=[]
            for i in range(count):
                person=self.form(f'Pasajero {i+1}',[('Nombre',''),('Documento','')]);
                if not person:return
                people.append(person)
            if messagebox.askyesno('Confirmar reserva',f'Total: ${row[4]*count}'): messagebox.showinfo('Reserva',f'Reserva N° {self.service.reserve(row[0],people)} confirmada.'); self.offers()
        actions=[('Ver itinerario',itinerary),('Actualizar',self.offers)]
        if self.service.account.role=='client':actions.insert(0,('Reservar',reserve))
        self.heading('Explora nuestros paquetes','Selecciona una oferta para conocer su itinerario o reservar.')
        rows=self.service.offers()
        self.rows=rows
        self.tree=ttk.Treeview(self.content,columns=tuple(range(6)),show='headings',height=1)
        self.tree.pack_forget()
        canvas=tk.Canvas(self.content,bg='#e5eff1',highlightthickness=0); canvas.pack(side='left',fill='both',expand=True)
        scroll=ttk.Scrollbar(self.content,command=canvas.yview); scroll.pack(side='right',fill='y'); canvas.configure(yscrollcommand=scroll.set)
        grid=tk.Frame(canvas,bg='#e5eff1'); canvas.create_window((0,0),window=grid,anchor='nw'); grid.bind('<Configure>',lambda e:canvas.configure(scrollregion=canvas.bbox('all'))); canvas.bind('<MouseWheel>',lambda e:canvas.yview_scroll(-int(e.delta/120),'units'))
        from src.presentation.backgrounds import canvas_background
        canvas_background(canvas,'packages')
        from PIL import Image,ImageTk,ImageOps
        self.photos=[]
        for i,row in enumerate(rows):
            self.tree.insert('', 'end',iid=str(i),values=row)
            card=tk.Frame(grid,bg='white',padx=12,pady=12); card.grid(row=i//2,column=i%2,padx=8,pady=8,sticky='nsew')
            from src.presentation.photos import package_photo
            #photo=ImageTk.PhotoImage(ImageOps.fit(package_photo(row[1],i),(290,135))); self.photos.append(photo)
            
            img = package_photo(row[1], i)

            if img is not None:
                photo = ImageTk.PhotoImage(
                    ImageOps.fit(img, (290, 135))
                )
                self.photos.append(photo)
                # Aquí conserva tu código actual para mostrar la foto
            else:
                photo = None
                
            image_label=tk.Label(card,image=photo,bg='white'); image_label.pack()
            from src.presentation.photos import load_online
            load_online(image_label,row[1],(290,135))
            tk.Label(card,text=row[1],font=('Segoe UI',15,'bold'),bg='white',fg='#143548',wraplength=290).pack(anchor='w',pady=5)
            tk.Label(card,text=f'{row[2]} — {row[3]} | {row[5]} cupos',bg='white').pack(anchor='w')
            tk.Label(card,text=f'$ {row[4]:,.0f} CLP / persona',font=('Segoe UI',15,'bold'),fg='#008b87',bg='white').pack(anchor='w',pady=5)
            def choose(action,index=i):
                self.tree.selection_set(str(index)); action()
            self.button(card,'Ver itinerario',lambda index=i:choose(itinerary,index)).pack(side='left',padx=3)
            if self.service.account.role=='admin': self.button(card,'Foto',lambda name=row[1]:self.change_photo(name)).pack(side='left',padx=3)
            if self.service.account.role=='client': self.button(card,'Reservar',lambda index=i:choose(reserve,index)).pack(side='left',padx=3)
        if not rows: tk.Label(grid,text='No hay salidas disponibles. El administrador puede publicar ofertas o cargar datos iniciales desde Inicio.',bg='white',padx=20,pady=20,wraplength=550).grid(row=0,column=0)

    def change_photo(self,name):
        from tkinter import filedialog
        from src.presentation.photos import save_photo
        path=filedialog.askopenfilename(filetypes=[('Imágenes','*.jpg *.jpeg *.png *.webp')])
        if path: save_photo(name,path); self.offers()

    def reservations(self):
        def cancel():
            if messagebox.askyesno('Cancelar','¿Cancelar la reserva completa y liberar los cupos?'):
                self.service.cancel(self.selected()[0]); self.reservations()
        rows=[(*r[:-1], 'Cancelada' if r[-1]=='cancelled' else 'Confirmada') for r in self.service.reservations()]
        self.table('Reservas e historial',('ID','Paquete','Salida','Cliente','Precio unit.','Pasajeros','Total','Estado'),rows,[('Ver seguimiento',lambda:self.history(self.selected()[0])),('Cancelar reserva',cancel)])

    def history(self,reservation_id):
        labels={'pending':'Pendiente','current':'En curso','completed':'Completada'}
        rows=[(*r[:4],labels[r[4]],*r[5:]) for r in self.service.history(reservation_id)]
        actions=[('Volver',self.reservations)]
        def advance(): self.service.advance(self.selected()[0]); self.history(reservation_id)
        if self.service.account.role=='admin':actions.append(('Avanzar etapa',advance))
        self.table(f'Seguimiento · Reserva {reservation_id}',('ID','Pasajero','Orden','Destino','Estado','Inicio real','Fin real','Responsable'),rows,actions)

    def report(self):
        data=self.form('Filtrar pasajeros',[('ID paquete (vacío = todos)',''),('Desde (AAAA-MM-DD)','2026-01-01'),('Hasta (AAAA-MM-DD)','2028-12-31'),('Estado: pendiente / viajando / finalizado (vacío = todos)','')]);
        if not data:return
        states={'pendiente':'pending','viajando':'travelling','finalizado':'finished','':''}; status=states.get(data[3].strip().lower());
        if status is None:raise ValueError('Estado inválido.')
        rows=self.service.passenger_report(int(data[0]) if data[0] else None,data[1],data[2],status); labels={'pending':'Pendiente','travelling':'Viajando','finished':'Finalizado'}
        self.table('Reporte de pasajeros',('Nombre','Documento','Paquete','Salida','Estado'),[(*r[:4],labels[r[4]]) for r in rows],[('Cambiar filtros',self.report)])

def main():
    load_config(); ctk.set_appearance_mode("light"); root=ctk.CTk(); engine=os.getenv('DB_ENGINE','sqlite').lower()
    try:
        db=connect(engine); initialize(db,engine); service=TravelService(Repository(db,engine)); from src.services.demo_service import initialize_demo; initialize_demo(service); Application(root,service,engine); root.mainloop(); db.close()
    except Exception:
        messagebox.showerror('Conexión','No se pudo iniciar. Revisa el archivo .env y la base de datos.'); root.destroy()

if __name__=='__main__': main()
