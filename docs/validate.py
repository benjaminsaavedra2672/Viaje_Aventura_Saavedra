import sqlite3
from pathlib import Path
root=Path(__file__).resolve().parents[1]
db=sqlite3.connect(':memory:'); db.execute('PRAGMA foreign_keys=ON')
for f in ('sqlite.sql','example.sql'): db.executescript((root/'sql'/f).read_text())
queries=[
('Paquetes con destinos retirados','SELECT p.name,d.name FROM packages p JOIN package_destinations pd ON p.id=pd.package_id JOIN destinations d ON d.id=pd.destination_id WHERE d.active=0'),
('Orden de visita','SELECT pd.stage_order,d.name FROM package_destinations pd JOIN destinations d ON d.id=pd.destination_id WHERE pd.package_id=1 ORDER BY pd.stage_order'),
('Cupos independientes','SELECT id,start_date,capacity FROM package_departures WHERE package_id=1'),
('Comprador y pasajeros','SELECT u.email,p.name FROM reservations r JOIN users u ON u.id=r.user_id JOIN reservation_passengers rp ON rp.reservation_id=r.id JOIN passengers p ON p.id=rp.passenger_id WHERE r.id=1'),
('Cupos disponibles','SELECT d.id,d.capacity-(SELECT COUNT(*) FROM reservation_passengers rp JOIN reservations r ON r.id=rp.reservation_id WHERE r.departure_id=d.id AND r.status=\'confirmed\') FROM package_departures d'),
('Estados de pasajeros','SELECT rp.status,COUNT(*) FROM reservation_passengers rp JOIN reservations r ON r.id=rp.reservation_id WHERE r.status=\'confirmed\' GROUP BY rp.status'),
('Etapas de Ana','SELECT ds.stage_name,rs.status FROM reservation_stages rs JOIN departure_stages ds ON ds.id=rs.stage_id WHERE rs.reservation_passenger_id=1 ORDER BY ds.stage_order'),
('Fechas y responsables','SELECT rp.reservation_id,rs.started_at,rs.finished_at,u.email FROM reservation_stages rs JOIN reservation_passengers rp ON rp.id=rs.reservation_passenger_id LEFT JOIN users u ON u.id=rs.responsible_id'),
('Pasajeros por periodo','SELECT COUNT(*) FROM reservation_passengers rp JOIN reservations r ON r.id=rp.reservation_id JOIN package_departures d ON d.id=r.departure_id WHERE d.package_id=1 AND d.start_date BETWEEN \'2026-12-01\' AND \'2026-12-31\' AND r.status=\'confirmed\''),
('Precio e itinerario histórico','SELECT r.booked_price,ds.stage_order,ds.destination_name FROM reservations r JOIN departure_stages ds ON ds.departure_id=r.departure_id WHERE r.id=1 ORDER BY ds.stage_order')]
for i,(title,q) in enumerate(queries,1): print(f'{i}. {title}\nSQL: {q}\nResultado: {db.execute(q).fetchall()}\n')
# Comprobación adicional de auditoría: editar maestro no cambia la copia histórica.
before=db.execute(queries[9][1]).fetchall()
db.execute("UPDATE destinations SET name='Santiago actualizado',cost=999 WHERE id=1")
assert db.execute(queries[9][1]).fetchall()==before
print('Auditoría: modificar destino maestro conserva precio e itinerario histórico: OK')
# Mini desafío: simulación de la regla, no implementación del servicio de reservas.
remaining=3
for requested in (2,2,1):
    accepted=requested<=remaining
    if accepted: remaining-=requested
    print(f'Solicitud {requested}: {"confirmar" if accepted else "rechazar"}; quedan {remaining}')
assert remaining==0
