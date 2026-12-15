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

## Interfaz renovada y vuelos
En Inicio, el administrador puede cargar datos iniciales en un catálogo vacío. Son ejemplos ficticios con fechas relativas al día de ejecución. No se crean cuentas automáticamente. El cliente ve las salidas como tarjetas y puede reservar desde ellas. Las imágenes incluidas son ilustraciones originales; opcionalmente configura TRAVEL_HERO_URL con una imagen HTTPS autorizada para descargarla al abrir Inicio (si falla se conserva la ilustración).

La consulta híbrida usa Aviationstack (`https://aviationstack.com/documentation`): registra una cuenta y configura AVIATIONSTACK_KEY en .env si tu plan permite el endpoint HTTPS de vuelos. Sin clave o ante un fallo se muestra una fila explícitamente ficticia. La API ofrece información de vuelos, no tarifas, paquetes ni disponibilidad comercial; no se venden vuelos reales. Los paquetes se gestionan localmente y sus precios se calculan a partir de los destinos. No se ha comprobado el proveedor con una clave real.

## Vuelos académicos y fotografías (v2)

Administrador: Buscar vuelos > seleccionar fila > Importar referencia de vuelo. Ajustar fechas futuras locales, precio ficticio y cupos. También se puede crear un vuelo desde Vuelos reservables > Nuevo vuelo. Cliente: Vuelos reservables > seleccionar fila > Reservar vuelo. Usar documentos ficticios. Historial de vuelos muestra reservas propias; administrador ve todas. No hay pagos ni emisión real. Los horarios importados se introducen manualmente para evitar confundir UTC con hora local.

Administrador: Editar salidas permite cambiar precio y capacidad, o eliminar salidas sin reservas. Los precios ya contratados se conservan. En Ofertas disponibles, botón Foto permite elegir una fotografía local por paquete. Para portada, copiar una imagen JPEG a assets/hero.jpg o configurar TRAVEL_HERO_URL en .env, por ejemplo https://images.unsplash.com/photo-1436491865332-7a61a109cc05?w=1400&q=85 (enlace de ejemplo no verificado). Si falla la descarga se conserva la imagen local. Las fotos reales no están incluidas en este ZIP.

Las tablas nuevas se crean al iniciar, sin borrar la BD anterior. Mantener copia de data/ y .env privados. No se verificó MySQL/MariaDB ni la API real en esta versión. Los diagramas originales no representan aún las tablas nuevas.

## V3
Vuelos y reservas integra la consulta Aviationstack y la copia local de observaciones. Los horarios de origen se normalizan a UTC; si ya pasaron, se desplazan a una fecha futura para las pruebas de evaluación. La fuente conserva la fecha original UTC. Los precios y cupos iniciales (129990 CLP, 12) son ficticios y editables; no se sobrescriben al consultar nuevamente. Sin API se conservan las ofertas locales. El administrador puede crear ofertas manuales. No hay pagos ni emisión de billetes. Las fotos de ejemplo se intentan descargar y guardar al abrir el catálogo; son referencias visuales genéricas, no ubicaciones verificadas. Si falla Internet, se conservan las ilustraciones. El administrador puede sustituirlas con Foto. Para cargar paquetes, entrar como administrador y pulsar Cargar datos iniciales en Inicio (catálogo vacío).

## V4: interfaz gráfica
Instalar las dependencias nuevamente (`py -m pip install -r requirements.txt`).
El inicio de sesión utiliza un fondo artístico local y controles CustomTkinter. La portada incluye un recorte de la fotografía mostrada por el usuario en la versión anterior. Las pantallas de gestión conservan componentes Tkinter/ttk compatibles. Las fotografías de paquetes conservan el mecanismo de la V3. No se modifica la lógica de reservas. CustomTkinter no estuvo disponible para instalación en el entorno de preparación, por lo que la interfaz V4 requiere comprobación en Windows.

## V5
- Copiar `.env` de V3/V4 y conservar la clave Aviationstack. Instalar requirements y ejecutar `py -m src.main`.
- Iniciar como administrador: catálogo vacío se carga automáticamente; botón Cargar datos iniciales recupera salidas faltantes sin duplicar las vigentes. No elimina reservas.
- Fondos JPG independientes en assets: login_background, dashboard_background, flights_background, packages_background, reservations_background, admin_background. Reemplazar por JPG de 1920x1080 con el mismo nombre. hero.jpg es la portada interior; TRAVEL_HERO_URL puede reemplazarla por una imagen remota.
- Fondos iniciales reutilizan imágenes existentes; las tarjetas y tablas opacas cubren parte del fondo. No son fotografías nuevas de cada destino.
- Error de búsqueda: corregido uso de config en CTkButton por configure. Si falla, revisar terminal; no compartir claves API. Reservas exclusivamente académicas.
- Pruebas locales SQLite; interfaz CTk, API en vivo y servidores MySQL/MariaDB pendientes de verificación.

## V6 — Correcciones
- La carga inicial se ejecuta antes del inicio de sesión, una vez por base de datos. Si se retiran ofertas después, no se recrean automáticamente.
- En Mis reservas se puede cancelar un paquete antes de iniciar el viaje; en Historial de vuelos se cancela cada pasajero. Se liberan cupos y se conserva el historial.
- Vuelos y reservas muestra todas las ofertas locales vigentes al entrar; Ver todos elimina el filtro de ruta. Los códigos manuales se normalizan a mayúsculas.
- Paquetes y salidas permite editar recorridos y eliminar plantillas sin salidas; los itinerarios publicados conservan sus etapas.
- Las tablas nuevas se crean al iniciar, sin borrar registros anteriores. Respaldar data y .env antes de actualizar.
- Limitación: un documento cancelado en un vuelo no puede volver a reservar esa misma oferta por la restricción única heredada; otro pasajero puede ocupar el cupo.
- Pruebas SQLite: 7 casos. No se verificó interfaz gráfica, API en vivo ni servidores MySQL/MariaDB.


### V8: ajuste visual
Botones nativos de CustomTkinter con esquinas del color del contenedor inmediato. Se elimina el fondo fotografico de los botones; se conserva el efecto de cristal de la portada y la logica de negocio de V7.
