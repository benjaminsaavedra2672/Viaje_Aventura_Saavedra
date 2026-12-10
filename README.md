# Viajes Aventura — TI3021

Aplicación Tkinter por capas. Windows (PowerShell), desde la raíz:

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
python -m src.main
```

SQLite funciona sin servidor. En la primera ejecución, pulsa Configurar administrador inicial y crea una contraseña propia. Registra clientes desde la pantalla de acceso. No hay contraseñas predeterminadas.

Para MySQL 8 o MariaDB 10.6+, crea una base vacía en el servidor con `CREATE DATABASE viajes_aventura CHARACTER SET utf8mb4;` y concede permisos sobre ella a tu usuario local. Edita `.env`: DB_ENGINE=mysql o mariadb, MYSQL_HOST, MYSQL_PORT, MYSQL_USER, MYSQL_PASSWORD, MYSQL_DATABASE. El mismo conector usa el protocolo MySQL para ambos. Reinicia la aplicación. Las tablas se crean automáticamente. Cada motor tiene datos independientes; no hay sincronización automática. No publiques `.env`.

Demostración: crea Santiago (100), Mendoza (200) y Buenos Aires (300); edita un destino y retira otro no utilizado. Crea paquete con dos IDs activos en orden. Programa salida futura de dos días y tres cupos. Registra Ana y Pedro; Ana reserva dos pasajeros, Pedro intenta dos (rechazo) y luego uno (éxito). Administrador avanza etapas de Ana; cliente consulta historial. Reinicia y verifica. Repite en cada motor.

```powershell
python -m unittest discover -s tests -v
```

Los tests automatizados usan SQLite temporal. MySQL/MariaDB requieren servidor real y comprobación manual. Los scripts SQL están en sql/. Los diagramas originales se conservan en docs/diagramas; los modelos actualizados se encuentran en docs/models.md. No ejecutar example.sql sobre datos reales.
