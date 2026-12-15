from decimal import Decimal
from datetime import date

class PackageAdmin:
    def __init__(self,service): self.service=service; self.repo=service.repo
    def edit_departure(self, departure_id, price, capacity):
        self.service.require('admin'); price=Decimal(str(price))
        if not price.is_finite() or price<0 or capacity<1: raise ValueError('Precio o cupos inválidos.')
        with self.repo.transaction() as c:
            lock='' if self.repo.engine=='sqlite' else ' FOR UPDATE'
            row=self.repo.execute(c,'SELECT start_date FROM package_departures WHERE id=?'+lock,(departure_id,)).fetchone()
            if not row or str(row[0])<str(date.today()):raise ValueError('Salida no editable.')
            used=self.repo.execute(c,"SELECT COUNT(*) FROM reservation_passengers rp JOIN reservations r ON r.id=rp.reservation_id WHERE r.departure_id=? AND r.status='confirmed'",(departure_id,)).fetchone()[0]
            if capacity<used:raise ValueError('Capacidad inferior a reservas existentes.')
            self.repo.execute(c,'UPDATE package_departures SET price=?,capacity=? WHERE id=?',(str(price),capacity,departure_id))
    def remove_departure(self, departure_id):
        self.service.require('admin')
        with self.repo.transaction() as c:
            lock='' if self.repo.engine=='sqlite' else ' FOR UPDATE'
            self.repo.execute(c,'SELECT id FROM package_departures WHERE id=?'+lock,(departure_id,)).fetchone()
            if self.repo.execute(c,'SELECT id FROM reservations WHERE departure_id=?',(departure_id,)).fetchone():raise ValueError('No se puede eliminar una salida con historial.')
            self.repo.execute(c,'DELETE FROM departure_stages WHERE departure_id=?',(departure_id,)); self.repo.execute(c,'DELETE FROM package_departures WHERE id=?',(departure_id,))
