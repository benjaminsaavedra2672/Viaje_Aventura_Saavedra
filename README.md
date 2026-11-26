# Viajes Aventura — Sprint 2
TI3021, Unidad 4, semana 2. CRUD de destinos por capas; diseño integrado de destinos, paquetes y reservas. No incluye todavía autenticación ni CRUD de paquetes/reservas.

## Ejecutar
Python 3.10+. Desde la raíz: `python src/main.py` (SQLite automático). Para MySQL instalar `python -m pip install -r requirements.txt`, crear una base vacía `CREATE DATABASE viajes_aventura CHARACTER SET utf8mb4;` y configurar variables de entorno según `.env.example`. En PowerShell: `$env:MYSQL_USER='root'`, `$env:MYSQL_PASSWORD='tu_clave'`, `$env:MYSQL_DATABASE='viajes_aventura'`. Ejecutar `python src/main.py --engine mysql`. El archivo .env.example es referencia, no se carga automáticamente. No subir credenciales. Usar una base nueva si existe un esquema antiguo: no se incluye migración.

## Pruebas
`python -m unittest discover -s tests -v` y `python docs/validate.py`. SQLite comprobado; MySQL requiere servidor externo y repetir registrar Santiago, Mendoza y Buenos Aires, buscar, modificar, retirar, intentar duplicado y nombre vacío, cerrar y reabrir. Guardar evidencia real. `sql/example.sql` es un conjunto ficticio para una base vacía, no ejecutar sobre datos existentes.

## Arquitectura
src/presentation (menú), src/services (casos de uso), src/domain (validación de entidad), src/persistence (DAO y conexión). El servicio utiliza dominio y DAO; el DAO usa el motor seleccionado. Scripts en sql, diseño y validación en docs. Retiro lógico preserva relaciones. 

## Entrega
Revisar diagramas y reglas con el equipo. Subir rama sprint-2, abrir PR hacia main, solicitar aprobación y enlazar commit/PR en Jira. No se ha publicado ni aprobado ningún PR. Ver docs/README.md para decisiones y docs/Sprint1.md para README anterior.

## Diagramas editables y requisitos
Abrir los siete archivos `.drawio` de `docs/diagramas/` en diagrams.net. El modelo v1 es el boceto de clases original; el v2 incorpora los cambios documentados en `docs/requerimientos.md`. Los métodos UML de paquetes y reservas representan diseño futuro. Para la prueba MySQL, utilizar una base de datos de pruebas vacía y ejecutar `python -m tests.mysql_smoke`. La evidencia SQLite está en `docs/pruebas.txt` y `docs/evidencia_validacion.txt`.
