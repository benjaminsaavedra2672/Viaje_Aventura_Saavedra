from datetime import date, datetime, timedelta
from decimal import Decimal
from src.domain.account import Account, hash_password, verify_password
from src.domain.destination import Destination

class TravelService:
    def __init__(self, repository):
        self.repo = repository
        self.account = None

    def require(self, role=None):
        if self.account is None or (role and self.account.role != role):
            raise ValueError('No tienes permiso para realizar esta acción.')
        return self.account.id

    def create_account(self, name, email, password, role='client'):
        name, email = name.strip(), email.strip().lower()
        if not name or len(name)>100 or '@' not in email or len(email)>254 or len(password)<8:
            raise ValueError('Ingresa nombre, correo válido y contraseña de al menos 8 caracteres.')
        with self.repo.transaction() as c:
            if role != 'client':
                if role != 'admin' or self.repo.execute(c,"SELECT id FROM users WHERE role='admin'").fetchone():
                    raise ValueError('No se puede crear otro administrador por esta vía.')
            self.repo.execute(c,'INSERT INTO users(name,email,password_hash,role) VALUES (?,?,?,?)',(name,email,hash_password(password),role))

    def login(self,email,password):
        self.account = None
        rows = self.repo.query('SELECT id,name,role,password_hash FROM users WHERE email=?',(email.strip().lower(),))
        if not rows or not verify_password(password,rows[0][3]):
            raise ValueError('Correo o contraseña incorrectos.')
        self.account = Account(*rows[0][:3])
        return self.account

    def logout(self):
        self.account = None

    def destinations(self):
        self.require('admin')
        return self.repo.query('SELECT id,name,location,cost,active FROM destinations ORDER BY id')

    def save_destination(self,name,location,cost,destination_id=None):
        self.require('admin')
        d=Destination(name,location,cost)
        with self.repo.transaction() as c:
            if destination_id is None:
                self.repo.execute(c,'INSERT INTO destinations(name,location,cost) VALUES (?,?,?)',(d.name,d.location,str(d.cost)))
            else:
                self.repo.execute(c,'UPDATE destinations SET name=?,location=?,cost=? WHERE id=?',(d.name,d.location,str(d.cost),destination_id))
            return c.lastrowid

    def retire(self,destination_id):
        self.require('admin')
        with self.repo.transaction() as c:
            self.repo.execute(c,'UPDATE destinations SET active=0 WHERE id=?',(destination_id,))

    def packages(self):
        self.require('admin')
        return self.repo.query('SELECT id,name FROM packages ORDER BY id')

    def create_package(self,name,destination_ids):
        self.require('admin')
        if not name.strip() or len(name)>100 or len(set(destination_ids))<2 or len(set(destination_ids))!=len(destination_ids):
            raise ValueError('Ingresa un nombre y al menos dos destinos distintos.')
        with self.repo.transaction() as c:
            self.repo.execute(c,'INSERT INTO packages(name) VALUES (?)',(name.strip(),)); package_id=c.lastrowid
            for order,destination_id in enumerate(destination_ids,1):
                row=self.repo.execute(c,'SELECT name FROM destinations WHERE id=? AND active=1',(destination_id,)).fetchone()
                if not row: raise ValueError('Destino inexistente o retirado.')
                self.repo.execute(c,'INSERT INTO package_destinations(package_id,destination_id,stage_order,stage_name,planned_start_day,planned_end_day) VALUES (?,?,?,?,?,?)',(package_id,destination_id,order,row[0],order,order))
            return package_id

    def publish(self,package_id,start,end,capacity):
        self.require('admin')
        start,end=date.fromisoformat(start),date.fromisoformat(end)
        if start<date.today() or end<start or capacity<1: raise ValueError('Fechas o cupos inválidos.')
        with self.repo.transaction() as c:
            rows=self.repo.execute(c,'SELECT pd.stage_order,d.name,d.location,d.cost,d.active FROM package_destinations pd JOIN destinations d ON d.id=pd.destination_id WHERE pd.package_id=? ORDER BY pd.stage_order',(package_id,)).fetchall()
            if len(rows)<2 or any(not r[4] for r in rows) or (end-start).days+1<len(rows): raise ValueError('El recorrido requiere destinos activos y un día por etapa.')
            price=sum(Decimal(str(r[3])) for r in rows)
            self.repo.execute(c,'INSERT INTO package_departures(package_id,start_date,end_date,price,capacity) VALUES (?,?,?,?,?)',(package_id,str(start),str(end),str(price),capacity)); departure_id=c.lastrowid
            for order,name,location,_,_ in rows:
                day=str(start+timedelta(days=order-1))
                self.repo.execute(c,'INSERT INTO departure_stages(departure_id,stage_order,destination_name,location,stage_name,planned_start_date,planned_end_date) VALUES (?,?,?,?,?,?,?)',(departure_id,order,name,location,name,day,day))
            return departure_id

    def offers(self):
        self.require()
        return self.repo.query("SELECT d.id,p.name,d.start_date,d.end_date,d.price,d.capacity-(SELECT COUNT(*) FROM reservation_passengers rp JOIN reservations r ON r.id=rp.reservation_id WHERE r.departure_id=d.id AND r.status='confirmed') FROM package_departures d JOIN packages p ON p.id=d.package_id WHERE d.start_date>=? ORDER BY d.start_date",(str(date.today()),))

    def itinerary(self,departure_id):
        self.require()
        return self.repo.query('SELECT stage_order,destination_name,location,planned_start_date FROM departure_stages WHERE departure_id=? ORDER BY stage_order',(departure_id,))

    def reserve(self,departure_id,passengers):
        user_id=self.require('client')
        passengers=[(n.strip(),d.strip().upper()) for n,d in passengers]
        if not passengers or any(not n or not d or len(n)>100 or len(d)>40 for n,d in passengers) or len({d for n,d in passengers})!=len(passengers): raise ValueError('Pasajeros inválidos o documentos repetidos.')
        with self.repo.transaction() as c:
            lock='' if self.repo.engine=='sqlite' else ' FOR UPDATE'
            row=self.repo.execute(c,'SELECT capacity,price,start_date FROM package_departures WHERE id=?'+lock,(departure_id,)).fetchone()
            if not row or str(row[2])<str(date.today()): raise ValueError('Salida no disponible.')
            used=self.repo.execute(c,"SELECT COUNT(*) FROM reservation_passengers rp JOIN reservations r ON r.id=rp.reservation_id WHERE r.departure_id=? AND r.status='confirmed'",(departure_id,)).fetchone()[0]
            if used+len(passengers)>row[0]: raise ValueError('No hay cupos suficientes.')
            self.repo.execute(c,"INSERT INTO reservations(user_id,departure_id,reservation_date,booked_price,status) VALUES (?,?,?,?,'confirmed')",(user_id,departure_id,str(date.today()),str(row[1]))); reservation_id=c.lastrowid
            stages=self.repo.execute(c,'SELECT id FROM departure_stages WHERE departure_id=?',(departure_id,)).fetchall()
            for name,document in passengers:
                existing=self.repo.execute(c,'SELECT id,name FROM passengers WHERE document=?',(document,)).fetchone()
                if existing:
                    if existing[1]!=name: raise ValueError('El documento ya está asociado a otro nombre.')
                    passenger_id=existing[0]
                else:
                    self.repo.execute(c,'INSERT INTO passengers(name,document) VALUES (?,?)',(name,document)); passenger_id=c.lastrowid
                if self.repo.execute(c,"SELECT rp.id FROM reservation_passengers rp JOIN reservations r ON r.id=rp.reservation_id WHERE rp.departure_id=? AND rp.passenger_id=? AND r.status='confirmed'",(departure_id,passenger_id)).fetchone(): raise ValueError('El pasajero ya tiene reserva para esta salida.')
                self.repo.execute(c,"INSERT INTO reservation_passengers(reservation_id,departure_id,passenger_id,status) VALUES (?,?,?,'pending')",(reservation_id,departure_id,passenger_id)); rp_id=c.lastrowid
                for (stage_id,) in stages:
                    self.repo.execute(c,"INSERT INTO reservation_stages(reservation_passenger_id,departure_id,stage_id,status) VALUES (?,?,?,'pending')",(rp_id,departure_id,stage_id))
            return reservation_id

    def reservations(self):
        user_id=self.require()
        sql='SELECT r.id,p.name,d.start_date,u.name,r.booked_price,COUNT(rp.id),r.booked_price*COUNT(rp.id),r.status FROM reservations r JOIN users u ON u.id=r.user_id JOIN package_departures d ON d.id=r.departure_id JOIN packages p ON p.id=d.package_id JOIN reservation_passengers rp ON rp.reservation_id=r.id'
        args=()
        if self.account.role=='client': sql+=' WHERE r.user_id=?'; args=(user_id,)
        return self.repo.query(sql+' GROUP BY r.id,p.name,d.start_date,u.name,r.booked_price,r.status ORDER BY r.id',args)

    def history(self,reservation_id):
        user_id=self.require()
        sql='SELECT rs.id,pa.name,ds.stage_order,ds.destination_name,rs.status,rs.started_at,rs.finished_at,u.name FROM reservation_stages rs JOIN reservation_passengers rp ON rp.id=rs.reservation_passenger_id JOIN passengers pa ON pa.id=rp.passenger_id JOIN reservations r ON r.id=rp.reservation_id JOIN departure_stages ds ON ds.id=rs.stage_id LEFT JOIN users u ON u.id=rs.responsible_id WHERE r.id=?'
        args=(reservation_id,)
        if self.account.role=='client': sql+=' AND r.user_id=?'; args+=(user_id,)
        return self.repo.query(sql+' ORDER BY rp.id,ds.stage_order',args)

    def advance(self,stage_id):
        admin=self.require('admin')
        with self.repo.transaction() as c:
            row=self.repo.execute(c,"SELECT rs.reservation_passenger_id,rs.status FROM reservation_stages rs JOIN reservation_passengers rp ON rp.id=rs.reservation_passenger_id JOIN reservations r ON r.id=rp.reservation_id WHERE rs.id=? AND r.status='confirmed'",(stage_id,)).fetchone()
            if not row: raise ValueError('Etapa inexistente.')
            rp_id,status=row
            lock='' if self.repo.engine=='sqlite' else ' FOR UPDATE'
            self.repo.execute(c,'SELECT id FROM reservation_passengers WHERE id=?'+lock,(rp_id,)).fetchone()
            first=self.repo.execute(c,"SELECT rs.id,rs.status FROM reservation_stages rs JOIN departure_stages ds ON ds.id=rs.stage_id WHERE rs.reservation_passenger_id=? AND rs.status<>'completed' ORDER BY ds.stage_order",(rp_id,)).fetchall()
            if not first or first[0][0]!=stage_id: raise ValueError('Debes avanzar las etapas en orden.')
            status=first[0][1]; now=datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            if status=='pending':
                self.repo.execute(c,"UPDATE reservation_stages SET status='current',started_at=?,responsible_id=? WHERE id=?",(now,admin,stage_id)); new_status='travelling'
            else:
                self.repo.execute(c,"UPDATE reservation_stages SET status='completed',finished_at=?,responsible_id=? WHERE id=?",(now,admin,stage_id)); new_status='finished' if len(first)==1 else 'travelling'
            self.repo.execute(c,'UPDATE reservation_passengers SET status=? WHERE id=?',(new_status,rp_id))
            self.repo.execute(c,'INSERT INTO stage_events(reservation_stage_id,status,changed_at,responsible_id) VALUES (?,?,?,?)',(stage_id,'current' if status=='pending' else 'completed',now,admin))

    def passenger_report(self,package_id,start,end,status):
        self.require('admin')
        if date.fromisoformat(start)>date.fromisoformat(end): raise ValueError('Período inválido.')
        sql="SELECT pa.name,pa.document,p.name,d.start_date,rp.status FROM reservation_passengers rp JOIN passengers pa ON pa.id=rp.passenger_id JOIN reservations r ON r.id=rp.reservation_id JOIN package_departures d ON d.id=r.departure_id JOIN packages p ON p.id=d.package_id WHERE r.status='confirmed' AND d.start_date BETWEEN ? AND ?"
        args=[start,end]
        if package_id: sql+=' AND p.id=?'; args.append(package_id)
        if status: sql+=' AND rp.status=?'; args.append(status)
        return self.repo.query(sql,args)

    def cancel(self,reservation_id):
        user=self.require()
        with self.repo.transaction() as c:
            lock='' if self.repo.engine=='sqlite' else ' FOR UPDATE'
            row=self.repo.execute(c,'SELECT departure_id,user_id,status FROM reservations WHERE id=?',(reservation_id,)).fetchone()
            if not row or (self.account.role=='client' and row[1]!=user): raise ValueError('Reserva inexistente o sin permiso.')
            departure=self.repo.execute(c,'SELECT start_date FROM package_departures WHERE id=?'+lock,(row[0],)).fetchone()
            if str(departure[0])<str(date.today()): raise ValueError('La salida ya comenzó.')
            if self.repo.execute(c,"SELECT id FROM reservation_passengers WHERE reservation_id=? AND status<>'pending'",(reservation_id,)).fetchone(): raise ValueError('El viaje ya comenzó.')
            self.repo.execute(c,"UPDATE reservations SET status='cancelled' WHERE id=? AND status='confirmed'",(reservation_id,))
            if not c.rowcount: raise ValueError('Reserva ya cancelada.')

    def edit_package(self, package_id, name, destination_ids):
        self.require('admin')
        if not name.strip() or len(name)>100 or len(destination_ids)<2 or len(set(destination_ids))!=len(destination_ids): raise ValueError('Ingresa un nombre y al menos dos destinos distintos.')
        with self.repo.transaction() as c:
            if not self.repo.execute(c,'SELECT id FROM packages WHERE id=?',(package_id,)).fetchone(): raise ValueError('Paquete inexistente.')
            # Existing departures retain their itinerary; keep the contracted package name stable.
            if self.repo.execute(c,'SELECT id FROM package_departures WHERE package_id=?',(package_id,)).fetchone():
                old=self.repo.execute(c,'SELECT name FROM packages WHERE id=?',(package_id,)).fetchone()[0]
                if old!=name.strip(): raise ValueError('No se puede renombrar un paquete con salidas históricas.')
            self.repo.execute(c,'UPDATE packages SET name=? WHERE id=?',(name.strip(),package_id))
            self.repo.execute(c,'DELETE FROM package_destinations WHERE package_id=?',(package_id,))
            for order,destination_id in enumerate(destination_ids,1):
                row=self.repo.execute(c,'SELECT name FROM destinations WHERE id=? AND active=1',(destination_id,)).fetchone()
                if not row: raise ValueError('Destino inexistente o retirado.')
                self.repo.execute(c,'INSERT INTO package_destinations(package_id,destination_id,stage_order,stage_name,planned_start_day,planned_end_day) VALUES (?,?,?,?,?,?)',(package_id,destination_id,order,row[0],order,order))

    def remove_package(self,package_id):
        self.require('admin')
        with self.repo.transaction() as c:
            if self.repo.execute(c,'SELECT id FROM package_departures WHERE package_id=?',(package_id,)).fetchone(): raise ValueError('El paquete tiene salidas; conserva su historial.')
            self.repo.execute(c,'DELETE FROM package_destinations WHERE package_id=?',(package_id,))
            self.repo.execute(c,'DELETE FROM packages WHERE id=?',(package_id,))
