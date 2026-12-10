# Requerimientos actualizados
| ID | Prioridad | Requerimiento | Criterio de aceptación | Alcance |
|---|---|---|---|---|
| RF01 | Alta | Registrar destino | Nombre, ubicación y costo válidos; ID generado | Implementado |
| RF02 | Alta | Consultar destinos | Listar y buscar por ID | Implementado |
| RF03 | Alta | Modificar destino | Cambio persiste al reiniciar | Implementado |
| RF04 | Alta | Retirar destino | Estado inactivo sin borrar relaciones | Implementado |
| RF05 | Alta | Preparar paquete | Al menos dos destinos activos ordenados | Implementado en servicio y GUI |
| RF06 | Alta | Ofrecer salidas | Fechas, precio y cupos independientes | Implementado en servicio y GUI |
| RF07 | Alta | Reservar pasajeros | Rechazar si plazas insuficientes | Implementado en servicio y GUI |
| RF08 | Alta | Seguimiento individual | Estado, fechas y responsable por etapa y pasajero | Implementado en servicio y GUI |
| RF09 | Alta | Consultar historial | Recuperar precio e itinerario contratado | Implementado en servicio y GUI |
| RF10 | Alta | Consultar pasajeros | Filtrar por paquete, período y estado | Implementado en servicio y GUI |
| RF11 | Alta | Registro y acceso | Cliente inicia sesión y solo consulta sus reservas | Implementado en servicio y GUI |
| RNF01 | Alta | Seguridad | SQL parametrizado; credenciales fuera de Git; futuros hashes de contraseña | Hash PBKDF2 y permisos implementados |
| RNF02 | Alta | Persistencia | Mismo CRUD en SQLite y MySQL; datos sobreviven reinicio | SQLite comprobado; MySQL y MariaDB pendientes de ejecución |
| RNF03 | Alta | Arquitectura | Presentación, servicio, dominio y persistencia separados | Implementado |

## Decisiones
Se conserva el boceto original en diagramas/Modelo_v1.drawio. Se conserva location y cost. Las fechas relativas del itinerario se guardan en package_destinations y las fechas concretas en departure_stages. El avance real se separa por pasajero. El precio contratado es unitario por pasajero. Las salidas publicadas conservan su itinerario; publicación, reserva y avance se implementan en TravelService. Los datos de ejemplo no son cuentas utilizables.
