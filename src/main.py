import os
from pathlib import Path
import tkinter as tk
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

class Application:
    def __init__(self,root,service,engine):
        self.root,self.service,self.engine=root,service,engine
        root.title('Viajes Aventura | Gestión turística'); root.geometry('1180x720'); root.minsize(900,580); root.configure(bg='#eef3f7')
        style=ttk.Style(); style.theme_use('clam'); style.configure('Treeview',rowheight=34,font=('Segoe UI',10),background='white',fieldbackground='white'); style.configure('Treeview.Heading',font=('Segoe UI',10,'bold'),background='#dce8ef'); style.configure('TButton',font=('Segoe UI',10),padding=9); style.configure('TEntry',padding=7)
        self.login_screen()

    def clear(self):
        for child in self.root.winfo_children(): child.destroy()

    def safe(self,action):
        try: action()
        except ValueError as exc: messagebox.showerror('Revisa los datos',str(exc) if not str(exc).startswith(('invalid literal','Invalid isoformat')) else 'Revisa los números y las fechas (AAAA-MM-DD).')
        except Exception: messagebox.showerror('No se pudo completar','Comprueba la conexión y que los datos no estén duplicados.')

    def form(self,title,fields):
        dialog=tk.Toplevel(self.root); dialog.title(title); dialog.configure(bg='white'); dialog.transient(self.root); dialog.grab_set(); dialog.resizable(False,False)
        values=[]; result=[]
        tk.Label(dialog,text=title,font=('Segoe UI',18,'bold'),bg='white',fg='#123247').pack(padx=28,pady=18)
        for label,default in fields:
            tk.Label(dialog,text=label,bg='white',anchor='w').pack(fill='x',padx=28)
            entry=ttk.Entry(dialog,width=58,show='*' if 'Contraseña' in label else ''); entry.insert(0,str(default)); entry.pack(padx=28,pady=(3,10)); values.append(entry)
        def submit():
            result.extend(e.get() for e in values); dialog.destroy()
        ttk.Button(dialog,text='Confirmar',command=submit).pack(pady=16); dialog.bind('<Return>',lambda event:submit()); dialog.wait_window(); return result or None

    def login_screen(self):
        self.clear(); self.service.logout()
        left=tk.Frame(self.root,bg='#123247',width=440); left.pack(side='left',fill='both'); left.pack_propagate(False)
        tk.Label(left,text='VIAJES\nAVENTURA',font=('Segoe UI',42,'bold'),fg='white',bg='#123247',justify='left').pack(anchor='w',padx=45,pady=(120,20))
        tk.Label(left,text='Tu próxima aventura comienza aquí.\nGestión de viajes y reservas.',font=('Segoe UI',14),fg='#a9d8d4',bg='#123247',justify='left').pack(anchor='w',padx=45)
        panel=tk.Frame(self.root,bg='white',padx=55,pady=45); panel.pack(expand=True)
        tk.Label(panel,text='Bienvenido',font=('Segoe UI',28,'bold'),bg='white',fg='#123247').pack(anchor='w',pady=12)
        entries=[]
        for label in ('Correo electrónico','Contraseña'):
            tk.Label(panel,text=label,bg='white').pack(anchor='w'); e=ttk.Entry(panel,width=38,show='*' if label=='Contraseña' else ''); e.pack(pady=(4,15)); entries.append(e)
        def login(): self.service.login(*(e.get() for e in entries)); self.dashboard()
        ttk.Button(panel,text='Iniciar sesión',command=lambda:self.safe(login)).pack(fill='x',pady=5)
        ttk.Button(panel,text='Crear cuenta de cliente',command=lambda:self.safe(self.register)).pack(fill='x')
        if not self.service.repo.query("SELECT id FROM users WHERE role='admin'"):
            ttk.Button(panel,text='Configurar administrador inicial',command=lambda:self.safe(lambda:self.register('admin'))).pack(fill='x',pady=8)
        tk.Label(panel,text='Motor de datos: '+self.engine.upper(),bg='white',fg='#52717e').pack(pady=16)

    def register(self,role='client'):
        data=self.form('Crear cuenta',[('Nombre',''),('Correo electrónico',''),('Contraseña (mínimo 8 caracteres)','')])
        if data: self.service.create_account(*data,role=role); messagebox.showinfo('Cuenta','Cuenta creada correctamente.'); self.login_screen()

    def dashboard(self):
        self.clear(); sidebar=tk.Frame(self.root,bg='#123247',width=225); sidebar.pack(side='left',fill='y'); sidebar.pack_propagate(False)
        tk.Label(sidebar,text='VIAJES AVENTURA',font=('Segoe UI',14,'bold'),fg='white',bg='#123247').pack(pady=(30,8)); tk.Label(sidebar,text=self.service.account.name,fg='#a9d8d4',bg='#123247').pack(pady=(0,25))
        pages=[('Ofertas disponibles',self.offers),('Mis reservas' if self.service.account.role=='client' else 'Reservas y seguimiento',self.reservations)]
        if self.service.account.role=='admin': pages=[('Destinos',self.destinations),('Paquetes y salidas',self.packages)]+pages+[('Reporte de pasajeros',self.report)]
        for label,action in pages: tk.Button(sidebar,text=label,command=lambda a=action:self.safe(a),bg='#20465a',fg='white',activebackground='#287d80',activeforeground='white',relief='flat',anchor='w',padx=16,pady=12).pack(fill='x',padx=10,pady=3)
        tk.Button(sidebar,text='Cerrar sesión',command=self.login_screen,bg='#123247',fg='white',relief='flat').pack(side='bottom',pady=25)
        self.content=tk.Frame(self.root,bg='#eef3f7',padx=28,pady=24); self.content.pack(side='left',fill='both',expand=True); self.safe(pages[0][1])

    def table(self,title,columns,rows,actions=()):
        for child in self.content.winfo_children(): child.destroy()
        tk.Label(self.content,text=title,font=('Segoe UI',26,'bold'),bg='#eef3f7',fg='#123247').pack(anchor='w'); tk.Label(self.content,text=f'{len(rows)} registros  •  {self.engine.upper()}',bg='#eef3f7',fg='#52717e').pack(anchor='w',pady=(0,18))
        bar=tk.Frame(self.content,bg='#eef3f7'); bar.pack(fill='x',pady=(0,12))
        for label,action in actions: ttk.Button(bar,text=label,command=lambda a=action:self.safe(a)).pack(side='left',padx=(0,6))
        frame=tk.Frame(self.content,bg='white'); frame.pack(fill='both',expand=True)
        self.tree=ttk.Treeview(frame,columns=list(range(len(columns))),show='headings',selectmode='browse'); self.tree.pack(side='left',fill='both',expand=True)
        scroll=ttk.Scrollbar(frame,command=self.tree.yview); scroll.pack(side='right',fill='y'); self.tree.configure(yscrollcommand=scroll.set)
        for i,label in enumerate(columns): self.tree.heading(i,text=label); self.tree.column(i,width=100,minwidth=55)
        self.rows=rows
        for i,row in enumerate(rows): self.tree.insert('', 'end',iid=str(i),values=['—' if v is None else v for v in row])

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
        self.table('Paquetes turísticos',('ID','Nombre'),self.service.packages(),[('Nuevo paquete',create),('Programar salida',publish)])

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
        self.table('Salidas disponibles',('ID','Paquete','Inicio','Fin','Precio unitario','Cupos libres'),self.service.offers(),actions)

    def reservations(self):
        self.table('Reservas e historial',('ID','Paquete','Salida','Cliente','Precio unit.','Pasajeros','Total'),self.service.reservations(),[('Ver seguimiento',lambda:self.history(self.selected()[0]))])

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
    load_config(); root=tk.Tk(); engine=os.getenv('DB_ENGINE','sqlite').lower()
    try:
        db=connect(engine); initialize(db,engine); Application(root,TravelService(Repository(db,engine)),engine); root.mainloop(); db.close()
    except Exception:
        messagebox.showerror('Conexión','No se pudo iniciar. Revisa el archivo .env y la base de datos.'); root.destroy()

if __name__=='__main__': main()
