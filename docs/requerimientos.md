# Requerimientos actualizados
| ID | Prioridad | Requerimiento | Criterio de aceptación | Alcance |
|---|---|---|---|---|
| RF01 | Alta | Registrar destino | Nombre, ubicación y costo válidos; ID generado | Implementado |
| RF02 | Alta | Consultar destinos | Listar y buscar por ID | Implementado |
| RF03 | Alta | Modificar destino | Cambio persiste al reiniciar | Implementado |
| RF04 | Alta | Retirar destino | Estado inactivo sin borrar relaciones | Implementado |
| RF05 | Alta | Preparar paquete | Al menos dos destinos activos ordenados | Diseño |
| RF06 | Alta | Ofrecer salidas | Fechas, precio y cupos independientes | Diseño |
| RF07 | Alta | Reservar pasajeros | Rechazar si plazas insuficientes | Diseño |
| RF08 | Alta | Seguimiento individual | Estado, fechas y responsable por etapa y pasajero | Diseño |
| RF09 | Alta | Consultar historial | Recuperar precio e itinerario contratado | Diseño |
| RF10 | Alta | Consultar pasajeros | Filtrar por paquete, período y estado | Diseño |
| RF11 | Alta | Registro y acceso | Cliente inicia sesión y solo consulta sus reservas | Diseño |
| RNF01 | Alta | Seguridad | SQL parametrizado; credenciales fuera de Git; futuros hashes de contraseña | Parcial: acceso pendiente |
| RNF02 | Alta | Persistencia | Mismo CRUD en SQLite y MySQL; datos sobreviven reinicio | SQLite comprobado; MySQL pendiente de ejecución |
| RNF03 | Alta | Arquitectura | Presentación, servicio, dominio y persistencia separados | Implementado |

## Decisiones
Se conserva el boceto original en diagramas/Modelo_v1.drawio. Se conserva location y cost. Las fechas relativas del itinerario se guardan en package_destinations y las fechas concretas en departure_stages. El avance real se separa por pasajero. El precio contratado es unitario por pasajero. Las salidas publicadas conservan su itinerario; las reglas de publicación, reserva y avance se implementarán en el próximo sprint. Los datos de ejemplo no son cuentas utilizables.
