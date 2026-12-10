# Modelos actualizados
## Modelo físico v2
Los scripts SQL son la definición física completa (tipos, PK, FK, CHECK y UNIQUE). Relaciones:
```mermaid
erDiagram
 users ||--o{ reservations : books
 packages ||--o{ package_destinations : contains
 destinations ||--o{ package_destinations : reused
 packages ||--o{ package_departures : offers
 package_departures ||--o{ departure_stages : snapshots
 package_departures ||--o{ reservations : receives
 reservations ||--o{ reservation_passengers : includes
 passengers ||--o{ reservation_passengers : travels
 reservation_passengers ||--o{ reservation_stages : tracks
 departure_stages ||--o{ reservation_stages : defines
 reservation_stages ||--o{ stage_events : logs
 users ||--o{ stage_events : records
```
## UML de clases de implementación
```mermaid
classDiagram
 class Application { +dashboard() +destinations() +offers() +history() }
 class TravelService { +login() +create_package() +publish() +reserve() +advance() +passenger_report() }
 class Repository { +transaction() +execute() +query() }
 class Account { +int id +str name +str role }
 class Destination { +str name +str location +Decimal cost }
 Application --> TravelService
 TravelService --> Repository
 TravelService --> Account
 TravelService ..> Destination
```
Los diagramas BPMN y casos de uso editables del proyecto original se conservan en diagramas/. El archivo de casos de uso completo está también en la raíz. Revisar que reflejen la política final: retiro lógico, una etapa por día, avance secuencial y registro de eventos.
