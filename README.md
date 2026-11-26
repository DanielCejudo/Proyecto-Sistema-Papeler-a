# Sistema de papelería

Aplicación web para administrar productos, controlar existencias y registrar ventas. Esta guía permite al profesor iniciar el proyecto en su computadora y comprobar sus funciones.

## Tecnologías

El proyecto utiliza Python, Django, Bootstrap 5 y PostgreSQL 15. Docker Compose crea los servicios `web` y `db` y los conecta entre sí. Docker instala Python y las dependencias dentro del contenedor.

La configuración actual de `config/settings.py` utiliza PostgreSQL con el servidor `db`, accesible desde la red de Compose. Los comandos de Django de esta guía se ejecutan dentro de `web`.

## Requisitos

- Docker con Docker Compose instalado e iniciado. En Windows y macOS puede utilizar Docker Desktop. En Linux puede utilizar Docker Engine con el complemento Compose.
- En Windows, Docker Desktop debe usar contenedores Linux.
- Conexión a Internet para descargar imágenes y dependencias en la primera construcción. La interfaz carga Bootstrap desde una CDN.
- Puertos `8000` y `5432` disponibles.
- La carpeta completa del proyecto, con `config`, `inventario`, `ventas`, `manage.py`, `requirements.txt`, `Dockerfile` y `docker-compose.yml`.

## Primera ejecución

### 1 Abrir una terminal en la carpeta del proyecto

Extraiga el proyecto si lo recibió comprimido. Abra PowerShell o Terminal en la carpeta que contiene `docker-compose.yml`. Si está en la carpeta que contiene el proyecto, entre con este comando.

```bash
cd papeleria_project
```

Compruebe las herramientas y la conexión con el motor Docker.

```bash
docker --version
docker compose version
docker info
```

Si `docker info` muestra un error de conexión, inicie Docker y vuelva a comprobarlo.

### 2 Iniciar la base de datos

```bash
docker compose up -d db
```

Compruebe que PostgreSQL esté preparado para aceptar conexiones.

```bash
docker compose exec db pg_isready -U papeleria_user -d papeleria_db
```

Cuando aparezca `accepting connections`, continúe. Si aparece `rejecting connections` o `no response`, espere unos segundos y repita la comprobación.

### 3 Construir e iniciar la aplicación

```bash
docker compose up -d --build web
```

La primera construcción puede tardar varios minutos. El contenedor instala las dependencias y su comando de arranque ejecuta `makemigrations`, `migrate` y el servidor de desarrollo de Django.

Compruebe el estado y los mensajes del servidor.

```bash
docker compose ps
docker compose logs --tail=80 web
```

Los servicios `db` y `web` deben aparecer en ejecución. Los mensajes de `web` deben mostrar el inicio del servidor sin errores que impidan arrancar.

### 4 Crear su cuenta de administrador

Con `web` en funcionamiento, ejecute este comando.

```bash
docker compose exec web python manage.py createsuperuser
```

Introduzca un nombre de usuario, el correo solicitado y una contraseña que cumpla las validaciones. La terminal oculta la contraseña mientras se escribe. Conserve los datos para ingresar al administrador.

### 5 Abrir las pantallas

- [Inventario](http://127.0.0.1:8000/inventario/)
- [Registro de ventas](http://127.0.0.1:8000/ventas/registrar/)
- [Historial](http://127.0.0.1:8000/ventas/historial/)
- [Administrador](http://127.0.0.1:8000/admin/)

La dirección raíz `http://127.0.0.1:8000/` devuelve 404 porque las pantallas están definidas bajo las rutas anteriores. Comience en `/inventario/`.

## Datos iniciales y prueba del sistema

Una instalación con un volumen PostgreSQL nuevo comienza con las tablas de la aplicación vacías después de migrar. El archivo `db.sqlite3` corresponde a una versión anterior y sus registros requieren una importación explícita para incorporarse a PostgreSQL. Puede evaluar el sistema creando datos propios.

1. Entre a `/admin/` con su cuenta y cree una categoría llamada `Cuadernos`.
2. Abra el inventario y pulse **Nuevo Producto**.
3. Complete el formulario con los valores de la tabla siguiente y guarde.
4. Pulse **Editar**, cambie el precio de venta a `40.00` y guarde.
5. Pulse **Vender**, seleccione el producto y escriba una cantidad de `3`.
6. Confirme la venta. Deben quedar `9` unidades.
7. Abra **Historial** y compruebe una venta de `3` piezas por `$120.00`. Los totales incluyen cualquier venta anterior.
8. Intente vender `999` unidades del mismo producto. Debe aparecer un error de stock insuficiente y conservarse las existencias.
9. Para probar la eliminación, utilice un producto de prueba, pulse **Eliminar** y confirme. El producto desaparece del inventario y sus ventas conservan cantidad, importe y fecha, con la referencia al producto vacía.

| Campo | Valor de prueba |
| --- | --- |
| Código de barras | `PRUEBA-001` |
| Nombre | Cuaderno de prueba |
| Categoría | Cuadernos |
| Precio de compra | `20.00` |
| Precio de venta inicial | `35.00` |
| Stock inicial | `12` |

Si repite el alta, use un código de barras distinto o edite el producto existente. El código debe ser único. Para el recorrido de venta, utilice cantidades enteras positivas.

## Detener y volver a iniciar

Para detener los servicios y retirar sus contenedores, ejecute este comando desde la carpeta del proyecto.

```bash
docker compose down
```

Los datos permanecen en el volumen PostgreSQL `postgres_data` administrado por Compose, incluida la cuenta creada. Para volver a iniciar, repita el inicio de `db`, la comprobación con `pg_isready` y el inicio de `web`. Si la imagen ya está construida y las dependencias siguen iguales, puede utilizar `docker compose up -d web` en el último paso.

## Comandos de revisión

Con `web` en funcionamiento, puede ejecutar estas comprobaciones.

```bash
docker compose exec web python manage.py check
docker compose exec web python manage.py showmigrations
docker compose exec web python manage.py test
```

`check` revisa la configuración. `showmigrations` marca con `[X]` las migraciones aplicadas. El proyecto contiene actualmente cero casos de prueba automatizados, por lo que `test` informa esa cantidad. El recorrido manual anterior permite comprobar las operaciones principales.

Para seguir los mensajes del servidor en tiempo real, ejecute este comando.

```bash
docker compose logs -f web
```

Pulse `Ctrl+C` para salir del seguimiento. Los servicios iniciados con `-d` continúan en ejecución.

## Solución de problemas

### Docker no conecta con el motor

Inicie Docker Desktop o el servicio Docker y espere a que esté listo. Compruebe con `docker info`. En Windows, revise que esté utilizando contenedores Linux.

### Puerto 8000 ocupado

Cierre la aplicación que usa ese puerto o cambie la publicación de `web` en `docker-compose.yml` de `"8000:8000"` a `"8001:8000"`. Ejecute `docker compose up -d web` y abra `http://127.0.0.1:8001/inventario/`.

### Puerto 5432 ocupado

Puede cambiar la publicación de `db` de `"5432:5432"` a `"5433:5432"`. Ejecute `docker compose up -d db`, compruebe su disponibilidad y después inicie `web`. Django sigue utilizando `db:5432` dentro de Docker.

### Error de conexión con PostgreSQL

Consulte los mensajes de la base y compruebe su disponibilidad.

```bash
docker compose logs --tail=80 db
docker compose exec db pg_isready -U papeleria_user -d papeleria_db
```

Cuando PostgreSQL acepte conexiones, reinicie Django.

```bash
docker compose restart web
docker compose logs --tail=80 web
```

El archivo Compose establece el orden de arranque con `depends_on`; Django requiere que la base ya acepte conexiones para migrar. Si cambió credenciales en un volumen existente, deben coincidir con las de la base inicializada y las de `config/settings.py`.

### Inventario o selector de categorías vacío

Cree categorías desde `/admin/` y después agregue productos. El formulario de alta requiere una categoría. El registro de ventas requiere un producto disponible.

### Contraseña administrativa olvidada

Ejecute este comando sustituyendo `nombre_usuario` por su cuenta.

```bash
docker compose exec web python manage.py changepassword nombre_usuario
```

### Pantalla sin estilos

Compruebe el acceso a Internet y a `cdn.jsdelivr.net`, desde donde se carga Bootstrap. Después recargue la página.

## Rutas y estructura del código

| Ruta | Función |
| --- | --- |
| `/inventario/` | Listar productos |
| `/inventario/agregar/` | Agregar producto |
| `/inventario/editar/<id>/` | Editar producto |
| `/inventario/eliminar/<id>/` | Confirmar eliminación |
| `/ventas/registrar/` | Registrar venta |
| `/ventas/historial/` | Consultar ventas y totales |
| `/admin/` | Administrar categorías y productos |

`<id>` representa el número del producto. Los botones de la interfaz generan estas direcciones.

```text
papeleria_project/
├── config/              # Configuración de Django y rutas generales
├── inventario/          # Modelos, formularios, vistas y HTML de inventario
├── ventas/              # Modelos, formularios, vistas y HTML de ventas
├── manage.py            # Comandos administrativos
├── requirements.txt     # Dependencias de Python
├── Dockerfile           # Imagen del servicio web
├── docker-compose.yml   # Servicios web y PostgreSQL
├── db.sqlite3           # Archivo de datos de la versión anterior
└── README.md
```

El navegador solicita una ruta, Django ejecuta la vista, los formularios validan los datos y los modelos acceden a la base. Las plantillas generan la página HTML. En una venta, la vista calcula `precio_venta × cantidad`, descuenta las unidades y guarda la operación. El historial suma los importes y las piezas vendidas.

## Alcance de la entrega

El sistema está preparado para una demostración académica con el servidor de desarrollo de Django. Cada venta guarda un producto y una cantidad. El inventario marca en rojo los productos con menos de cinco unidades.

La configuración incluye `DEBUG=True`, credenciales de desarrollo y acceso abierto a las pantallas operativas. Un despliegue público requiere adaptar la seguridad y la configuración. Las instrucciones Docker y PostgreSQL se basan en los archivos actuales y quedan pendientes de comprobar en el equipo receptor.
