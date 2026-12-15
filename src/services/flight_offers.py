from datetime import datetime
from decimal import Decimal

class FlightOffers:
    def __init__(self, travel):
        self.travel=travel
        self.repo=travel.repo

    def publish(self, airline, code, origin, destination, departure, arrival, price, capacity, source):
        self.travel.require('admin')
        origin,destination=origin.strip().upper(),destination.strip().upper()
        departure=datetime.fromisoformat(departure); arrival=datetime.fromisoformat(arrival)
        if departure.tzinfo or arrival.tzinfo: raise ValueError('Usa fechas locales sin zona horaria.')
        price=Decimal(str(price))
        if not price.is_finite() or price<0 or capacity<1 or departure<=datetime.now() or arrival<=departure or origin==destination or not all(x.strip() for x in (airline,code,origin,destination)):
            raise ValueError('Revisa ruta, fechas futuras, precio y cupos.')
        with self.repo.transaction() as c:
            self.repo.execute(c,'INSERT INTO flight_offers(airline,code,origin,destination,departure,arrival,price,capacity,source,active) VALUES (?,?,?,?,?,?,?,?,?,1)',(airline,code,origin,destination,departure.isoformat(),arrival.isoformat(),str(price),capacity,source))
            return c.lastrowid

    def offers(self):
        self.travel.require()
        rows=self.repo.query('SELECT f.id,airline,code,origin,destination,departure,arrival,price,capacity-(SELECT COUNT(*) FROM flight_bookings b WHERE b.offer_id=f.id AND NOT EXISTS (SELECT 1 FROM flight_cancellations x WHERE x.booking_id=b.id)),source,active FROM flight_offers f ORDER BY departure')
        return rows if self.travel.account.role=='admin' else [r for r in rows if r[10] and r[8]>0 and datetime.fromisoformat(str(r[5]))>datetime.now()]

    def edit(self, offer_id, price, capacity, active):
        self.travel.require('admin'); price=Decimal(str(price))
        if not price.is_finite() or price<0 or capacity<1: raise ValueError('Precio o cupos inválidos.')
        with self.repo.transaction() as c:
            lock='' if self.repo.engine=='sqlite' else ' FOR UPDATE'
            if not self.repo.execute(c,'SELECT id FROM flight_offers WHERE id=?'+lock,(offer_id,)).fetchone(): raise ValueError('Oferta inexistente.')
            used=self.repo.execute(c,'SELECT COUNT(*) FROM flight_bookings b WHERE offer_id=? AND NOT EXISTS (SELECT 1 FROM flight_cancellations x WHERE x.booking_id=b.id)',(offer_id,)).fetchone()[0]
            if capacity<used: raise ValueError('No puedes reducir los cupos por debajo de las reservas.')
            self.repo.execute(c,'UPDATE flight_offers SET price=?,capacity=?,active=? WHERE id=?',(str(price),capacity,int(active),offer_id))

    def reserve(self, offer_id, people):
        user=self.travel.require('client'); people=[(n.strip(),d.strip().upper()) for n,d in people]
        if not people or any(not n or not d or len(n)>100 or len(d)>40 for n,d in people) or len({d for n,d in people})!=len(people): raise ValueError('Pasajeros inválidos o repetidos.')
        with self.repo.transaction() as c:
            lock='' if self.repo.engine=='sqlite' else ' FOR UPDATE'
            row=self.repo.execute(c,'SELECT capacity,price,departure,active FROM flight_offers WHERE id=?'+lock,(offer_id,)).fetchone()
            if not row or not row[3] or datetime.fromisoformat(str(row[2]))<=datetime.now(): raise ValueError('Vuelo no disponible.')
            used=self.repo.execute(c,'SELECT COUNT(*) FROM flight_bookings b WHERE offer_id=? AND NOT EXISTS (SELECT 1 FROM flight_cancellations x WHERE x.booking_id=b.id)',(offer_id,)).fetchone()[0]
            if used+len(people)>row[0]: raise ValueError('No hay cupos suficientes.')
            for name,doc in people:
                if self.repo.execute(c,'SELECT id FROM flight_bookings WHERE offer_id=? AND document=?',(offer_id,doc)).fetchone(): raise ValueError('Pasajero ya reservado.')
                self.repo.execute(c,'INSERT INTO flight_bookings(offer_id,user_id,passenger,document,booked_price) VALUES (?,?,?,?,?)',(offer_id,user,name,doc,str(row[1])))

    def history(self):
        user=self.travel.require(); sql="SELECT b.id,f.code,f.origin,f.destination,f.departure,b.passenger,b.booked_price,CASE WHEN EXISTS (SELECT 1 FROM flight_cancellations x WHERE x.booking_id=b.id) THEN 'cancelled' ELSE 'confirmed' END FROM flight_bookings b JOIN flight_offers f ON f.id=b.offer_id"
        return self.repo.query(sql+(' WHERE b.user_id=?' if self.travel.account.role=='client' else '')+' ORDER BY b.id',(user,) if self.travel.account.role=='client' else ())

    def sync_observations(self, origin, destination, rows):
        """Cache external observations as independent local offers."""
        self.travel.require()
        from datetime import timedelta, timezone
        with self.repo.transaction() as c:
            for airline, code, departure, arrival, status in rows:
                if not airline or not code: continue
                try:
                    start=datetime.fromisoformat(departure); end=datetime.fromisoformat(arrival)
                    if start.tzinfo: start=start.astimezone(timezone.utc).replace(tzinfo=None)
                    if end.tzinfo: end=end.astimezone(timezone.utc).replace(tzinfo=None)
                except (ValueError,TypeError): continue
                if end<=start: continue
                source='API '+start.isoformat()
                if self.repo.execute(c,'SELECT id FROM flight_offers WHERE code=? AND origin=? AND destination=? AND source=?',(code,origin,destination,source)).fetchone(): continue
                # Historical observations become future departures for evaluation.
                shift=max(0,(datetime.now().date()-start.date()).days+1) if start<=datetime.now() else 0
                start+=timedelta(days=shift); end+=timedelta(days=shift)
                self.repo.execute(c,'INSERT INTO flight_offers(airline,code,origin,destination,departure,arrival,price,capacity,source,active) VALUES (?,?,?,?,?,?,?,?,?,1)',(airline,code,origin,destination,start.isoformat(),end.isoformat(),'129990',12,source))

    def cancel(self, booking_id):
        user=self.travel.require()
        with self.repo.transaction() as c:
            lock='' if self.repo.engine=='sqlite' else ' FOR UPDATE'
            row=self.repo.execute(c,'SELECT offer_id,user_id FROM flight_bookings WHERE id=?',(booking_id,)).fetchone()
            if not row or (self.travel.account.role=='client' and row[1]!=user): raise ValueError('Reserva inexistente o sin permiso.')
            offer=self.repo.execute(c,'SELECT departure FROM flight_offers WHERE id=?'+lock,(row[0],)).fetchone()
            if datetime.fromisoformat(str(offer[0]))<=datetime.now(): raise ValueError('El vuelo ya salió.')
            if self.repo.execute(c,'SELECT booking_id FROM flight_cancellations WHERE booking_id=?',(booking_id,)).fetchone(): raise ValueError('Reserva ya cancelada.')
            self.repo.execute(c,'INSERT INTO flight_cancellations(booking_id,cancelled_at) VALUES (?,?)',(booking_id,datetime.now().isoformat()))
