# Diseño Sprint 2
Las diez consultas y resultados reproducibles están en validacion_bd.txt (ejecutar python docs/validate.py). Los datos son ficticios. El conteo del punto 9 representa plazas reservadas confirmadas, no necesariamente viajes finalizados; para viajes efectivamente realizados filtrar status finished. Los estados ausentes cuentan cero. 

Reglas: retiro lógico de destinos; no ofrecer destinos inactivos en nuevas salidas. Cada paquete ofrecido requiere dos destinos como mínimo. Cada salida conserva una copia de su itinerario en departure_stages y cada reserva su precio contratado. No modificar las copias históricas. Las etapas planificadas están en package_destinations; reservation_stages registra avances individuales. Las claves compuestas impiden mezclar salidas. En el futuro, confirmar cupos dentro de una transacción con bloqueo de la salida, contar pasajeros de reservas confirmadas, y crear reserva y pasajeros juntos. Validar administrador, orden de etapas y una etapa actual por pasajero en servicio. Estas reglas de paquetes y reservas son diseño, no código implementado en este sprint.

Mini desafío: capacidad 3; Ana pide 2, confirmar (queda 1); Pedro pide 2, rechazar (queda 1); tercera solicitud de 1, confirmar (queda 0).

Auditoría IA: riesgo de perder itinerario al editar destino; decisión propuesta: conservar copia por salida. Prueba: consulta 10 recupera nombres y precio de la copia; el destino Buenos Aires está inactivo y sigue visible históricamente. Riesgo de sobreventa concurrente: aceptar propuesta de transacción con bloqueo; implementación pendiente de sprint posterior. Validar decisiones con docente.

Ticket de salida: retiro lógico se representa en BPMN destinos, Destination.active y columna destinations.active. Prueba CRUD verifica persistencia del retiro. Próximo paso: integración de paquetes y reservas; asignar responsable en Jira.

## Relaciones justificadas
- users 1:N reservations: identifica al comprador; users 1:N reservation_stages: identifica al responsable (opcional mientras pendiente).
- packages 1:N package_destinations y destinations 1:N package_destinations: reutilización y orden de visita.
- packages 1:N package_departures: fechas y cupos independientes.
- package_departures 1:N departure_stages: copia histórica por salida; 1:N reservations: reserva una fecha concreta.
- reservations 1:N reservation_passengers y passengers 1:N reservation_passengers: varios viajeros por reserva y reutilización de identidad.
- reservation_passengers 1:N reservation_stages y departure_stages 1:N reservation_stages: seguimiento individual; las FK compuestas garantizan que ambos pertenezcan a la misma salida.
- Las relaciones 0..* del modelo admiten borradores; el mínimo de dos destinos y un pasajero se verifica al publicar/confirmar en el futuro servicio.

## Entrega Jira
Crear tarjetas para BD, BPMN, casos de uso, clases/arquitectura y CRUD. Enlazar archivos, evidencia y commit real; abrir PR a main, pedir revisión y aprobación. No simular aprobación. Usar rama feature/<clave-jira>-destination-crud.
