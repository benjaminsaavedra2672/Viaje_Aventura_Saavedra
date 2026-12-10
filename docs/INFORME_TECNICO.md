# Informe técnico — Viajes Aventura
Programación Orientada a Objetos Seguro · TI3021 · ES4
Autor: Benjamín Saavedra. Integrante adicional, docente y fecha: completar si corresponde.

## 1. Problema y requerimientos
La agencia necesita gestionar destinos reutilizables, paquetes con salidas y reservas de varios pasajeros. El objetivo es conservar cupos, precio e itinerario histórico y permitir seguimiento individual. Ver requerimientos.md para RF/RNF y criterios. Se adopta retiro lógico para preservar relaciones; una etapa por día y precio unitario igual a suma de costos de destinos.

## 2. Modelos
Ver diagramas originales y models.md; SQL define el modelo físico actualizado. Una salida conserva una copia del itinerario y una reserva conserva el precio contratado. Las relaciones compuestas impiden asociar etapas de otra salida. Los eventos conservan cada cambio de estado y su responsable.

## 3. Arquitectura y seguridad
Application recibe entradas; TravelService verifica roles y reglas; Account y Destination representan datos de dominio; Repository encapsula SQL parametrizado y transacciones. SQLite usa BEGIN IMMEDIATE y MySQL/MariaDB bloquea la fila de salida antes de contar cupos. PBKDF2 SHA-256 con sal aleatoria y 600000 iteraciones protege contraseñas. La configuración queda en .env local. El administrador inicial se configura en una base nueva bajo control del operador.

## 4. Gestión del proyecto
JIRA.md contiene las tarjetas de los tres sprints y criterios. Completar responsables, revisores, fechas y enlaces reales. Cada integración a main requiere PR aprobado. Repositorio: pendiente de enlace. Jira: pendiente de enlace. Commit final: pendiente.

## 5. Pruebas y uso de IA
Ver test_results.txt para ejecución real automatizada SQLite. Caso límite sugerido por IA: salida de tres cupos, solicitudes de dos, dos y uno. Se acepta la sugerencia porque permite verificar que no existe sobreventa; el test integrado comprueba rechazo de la segunda solicitud y disponibilidad final cero. También verifica permisos, historial ajeno, orden de etapas y persistencia. El diseño incorpora bloqueo transaccional para evitar una carrera entre reservas. La prueba concurrente y las ejecuciones MySQL/MariaDB quedan pendientes de servidor real. Adjuntar capturas propias de los tres motores y PR. No se afirma una corrección histórica que no haya ocurrido.

## 6. Entrega técnica
README explica instalación, motores y demostración. requirements.txt contiene el conector. Los scripts SQL y pruebas acompañan el código. La defensa debe mostrar una reserva, un rechazo por cupos, el avance y la recuperación tras reinicio. Completar portada y evidencias reales antes de entregar.
