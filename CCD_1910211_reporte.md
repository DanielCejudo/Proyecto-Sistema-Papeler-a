![Captura de pantalla](docs/img/reporte/Captura%20de%20pantalla%202026-12-01%20155822.png)

**UNIVERSIDAD AUTÓNOMA DEL ESTADO DE MÉXICO**

**FACULTAD DE INGENIERÍA**

Ingeniería en Computación

# Mi Papelería

Sistema web de inventario y registro de ventas

Proyecto final — Tecnologías Computacionales I

Diseño, implementación y evidencias de funcionamiento

Alumno: Daniel Cejudo Cejudo

Profesor: José Antonio Hernández Servín

Semestre: 9.º | Ciclo 2026B

Toluca, Estado de México — 1 de diciembre de 2026

## Resumen y contenido

Mi Papelería es un sistema web para administrar productos, controlar existencias y registrar ventas. Utiliza Django, PostgreSQL, Gunicorn y Nginx, coordinados mediante Docker Compose. El informe documenta el alcance funcional, las tecnologías, la arquitectura y las evidencias de operación, incluyendo la validación de existencias y el historial de ventas.

Palabras clave: desarrollo web, inventario, ventas, Django, PostgreSQL, Docker Compose.

| Sección                                           | Página |
| ------------------------------------------------- | ------ |
| 1. Descripción del proyecto / 2. Especificaciones | 3      |
| 3. Tecnologías utilizadas                         | 4      |
| 4. Arquitectura y despliegue                      | 5      |
| 5. Estructura del proyecto y modelo de datos      | 6      |
| 6. Flujo de la aplicación: consulta y registro    | 7      |
| 7. Flujo de la aplicación: edición y eliminación  | 8      |
| 8. Flujo de la aplicación: venta y disponibilidad | 9      |
| 9. Historial y evidencias de funcionamiento       | 10     |
| 10. Decisiones, alcance y conclusiones            | 11     |

## 1. Descripción del proyecto

Mi Papelería es una aplicación web que concentra el catálogo de productos, el control de existencias y el registro de ventas de una papelería. La versión desarrollada permite consultar, registrar, editar y eliminar productos, cobrar un producto por operación y revisar el historial de ingresos y artículos vendidos.

El propósito es facilitar las tareas diarias del negocio y relacionar cada venta con la actualización del inventario. El usuario trabaja desde el navegador; Django procesa las solicitudes y PostgreSQL almacena la información. El despliegue se organiza mediante Docker Compose.

## 2. Especificaciones de lo que se desea desarrollar

| Necesidad                  | Comportamiento implementado                                                                         |
| -------------------------- | --------------------------------------------------------------------------------------------------- |
| Control del catálogo       | Registrar código de barras, nombre, categoría, precios de compra y venta, y stock.                  |
| Consulta de inventario     | Mostrar productos en una tabla y señalar en rojo las existencias menores a cinco unidades.          |
| Mantenimiento de productos | Editar datos existentes y solicitar confirmación antes de eliminar un producto.                     |
| Registro de ventas         | Seleccionar un producto y una cantidad; calcular el total y descontar las unidades vendidas.        |
| Disponibilidad             | Rechazar la operación cuando la cantidad solicitada supera el stock disponible.                     |
| Seguimiento comercial      | Consultar fecha, producto, cantidad y total por venta, además de los acumulados.                    |
| Acceso y operación         | Exigir autenticación en las vistas del inventario y ventas; ejecutar los servicios en contenedores. |

El alcance actual corresponde a un punto de venta básico. Cada registro de venta contiene un solo producto y su cantidad; no se implementa un carrito con varios productos ni una integración de pagos bancarios.

## 3. Tecnologías utilizadas

La aplicación genera sus páginas en el servidor con plantillas de Django. La lógica de negocio se desarrolla en Python y la presentación combina HTML y estilos de Bootstrap. La siguiente tabla describe las tecnologías que aparecen en el código y en la configuración del proyecto.

| Tecnología               | Uso dentro del proyecto                                                                                                                            |
| ------------------------ | -------------------------------------------------------------------------------------------------------------------------------------------------- |
| Python 3.11              | Lenguaje del servidor; la imagen base del Dockerfile es python:3.11-slim.                                                                          |
| Django                   | Framework para modelos, vistas, formularios, rutas, sesiones y administración. requirements.txt declara Django>=5.0, sin fijar una versión exacta. |
| HTML y plantillas Django | Definen formularios, tablas y navegación; presentan los datos enviados por las vistas.                                                             |
| CSS y Bootstrap 5.3.0    | Bootstrap se carga desde un CDN en base.html. Sus clases definen colores, botones, tarjetas, tablas y distribución.                                |
| PostgreSQL 15            | Base de datos relacional configurada en settings.py y en el servicio db, con imagen postgres:15-alpine.                                            |
| psycopg2-binary          | Adaptador que permite a Django conectarse con PostgreSQL. Dependencia declarada: >=2.9.                                                            |
| Gunicorn                 | Servidor WSGI que ejecuta config.wsgi:application con tres procesos de trabajo en el puerto interno 8000. Dependencia: >=21.2.                     |
| Nginx 1.25               | Proxy inverso basado en nginx:1.25-alpine. Recibe solicitudes HTTP y sirve archivos estáticos.                                                     |
| Docker y Docker Compose  | Construyen y coordinan los servicios web, nginx y db, sus redes, variables y volúmenes.                                                            |
| Shell y YAML             | entrypoint.sh automatiza el arranque; compose.yaml y el flujo de GitHub Actions describen la infraestructura y la integración continua.            |
| Git y GitHub Actions     | El proyecto incluye control de versiones y una definición de flujo para construir servicios y ejecutar pruebas en cambios a main.                  |

### Uso de JavaScript y almacenamiento

No se identificó código JavaScript propio en las plantillas revisadas. Las operaciones se realizan mediante enlaces y formularios HTTP. Se eliminó db.sqlite3 del repositorio; la aplicación utiliza exclusivamente PostgreSQL 15 como base de datos.

## 4. Arquitectura y despliegue

![Imagen 2](docs/img/reporte/img2.png)

_Figura 1. Recorrido de las solicitudes y servicios definidos en la configuración._

El navegador accede al puerto 80 de Nginx. Las solicitudes de la aplicación se envían a web:8000, donde Gunicorn ejecuta Django. La aplicación consulta PostgreSQL a través de la red interna de Compose. Nginx entrega /static/ desde el volumen compartido con el servicio web.

![Captura de pantalla](docs/img/reporte/Captura%20de%20pantalla%202026-12-01%20002009.png)

_Figura 2. Captura proporcionada de docker ps: nginx y Django aparecen activos; PostgreSQL figura como healthy._

![Captura de pantalla](docs/img/reporte/Captura%20de%20pantalla%202026-12-01%20001953.png)

_Figura 3. Vista de Docker Desktop con los tres contenedores del proyecto en ejecución._

### Persistencia y secuencia de arranque

postgres_data conserva los archivos de PostgreSQL y static_volume comparte los estáticos entre Django y Nginx. Compose espera que la base de datos supere su comprobación pg_isready antes de iniciar web. entrypoint.sh ejecuta migraciones, recolecta estáticos, crea un administrador de prueba si no existe y arranca Gunicorn.

### Modelo de servicio y posible despliegue en la nube

La evidencia corresponde a un despliegue local. Como propuesta, la misma composición puede ejecutarse en una máquina virtual de un proveedor de infraestructura como servicio (IaaS), con Docker instalado. No se acredita una publicación en la nube. Ese paso requeriría configurar dominio, HTTPS, credenciales de producción y respaldos.

## 5. Estructura del proyecto y modelo de datos

| Ubicación                       | Responsabilidad                                                                                  |
| ------------------------------- | ------------------------------------------------------------------------------------------------ |
| config/                         | Configuración general, conexión a PostgreSQL, rutas principales y puntos de entrada WSGI/ASGI.   |
| inventario/                     | Modelos Categoria y Producto; formularios, vistas, rutas, migraciones y plantillas del catálogo. |
| ventas/                         | Modelo Venta; captura de operaciones, validación de stock, historial y acumulados.               |
| nginx/                          | Dockerfile del proxy y configuración para solicitudes dinámicas y archivos estáticos.            |
| Dockerfile y entrypoint.sh      | Construcción de la aplicación Python y preparación automática del servicio web.                  |
| compose.yaml                    | Definición de los tres servicios, volúmenes y dependencias de arranque.                          |
| requirements.txt y .env.example | Dependencias de Python y plantilla de variables del entorno.                                     |
| .github/workflows/              | Definición de la construcción y las pruebas de integración continua.                             |

### Organización de Django

El proyecto sigue la separación Modelo-Vista-Plantilla: los modelos describen los datos, las vistas procesan las solicitudes y las plantillas generan las pantallas. Los ModelForm construyen formularios a partir de los modelos y validan tipos y restricciones declaradas. Las rutas conectan cada dirección con su vista.

### Entidades y relaciones

| Entidad   | Datos principales y relación                                                                                                                                              |
| --------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Categoria | Nombre único y descripción opcional. Una categoría puede agrupar varios productos.                                                                                        |
| Producto  | Código de barras único cuando se informa, nombre, categoría, precio de compra, precio de venta, stock y fecha de alta. Pertenece a una categoría, que puede quedar vacía. |
| Venta     | Producto, cantidad, total y fecha de venta. Cada registro se relaciona con un producto; un producto puede tener muchas ventas.                                            |

Las relaciones Categoria → Producto y Producto → Venta son de uno a muchos. Ambas utilizan SET_NULL: al eliminar una categoría, sus productos conservan el resto de sus datos; al eliminar un producto, las ventas permanecen, aunque pierden el vínculo con su nombre. Los precios y totales se almacenan con campos decimales de dos posiciones.

El panel de administración registra Categoria y Producto. El acceso a las vistas de ambos módulos utiliza login_required y redirige a /admin/login/ cuando no existe una sesión autenticada.

## 6. Flujo de la aplicación: consulta y registro

### 6.1 Consulta del inventario

![Captura de pantalla](docs/img/reporte/Captura%20de%20pantalla%202026-12-01%20001614.png)

_Figura 4. Pantalla principal del inventario: productos, existencias y acciones disponibles._

El usuario entra a /inventario/ y consulta código, nombre, categoría, precio de venta y stock. La captura muestra Cuaderno Raya a $27.00 con 19 unidades y Lapicero rojo a $9.00 con 22. Desde esta pantalla se accede a Nuevo Producto, Vender, Historial, Editar y Eliminar.

### 6.2 Alta de un producto

![Captura de pantalla](docs/img/reporte/Captura%20de%20pantalla%202026-12-01%20001623.png)

_Figura 5. Formulario para registrar un producto y establecer sus existencias iniciales._

Al seleccionar Nuevo Producto se abre /inventario/agregar/. Se capturan código de barras, nombre, categoría, precios de compra y venta y stock. Guardar Producto envía el formulario al servidor; si los datos son válidos, Django guarda el registro y regresa al inventario. Cancelar vuelve a la lista sin guardar.

## 7. Flujo de la aplicación: edición y eliminación

### 7.1 Edición de los datos

![Captura de pantalla](docs/img/reporte/Captura%20de%20pantalla%202026-12-01%20001915.png)

_Figura 6. Edición de Cuaderno Raya con los valores existentes cargados en el formulario._

Editar abre el formulario asociado al identificador del producto. La captura muestra el código 12345, la categoría Cuadernos, precio de compra de $23.00, precio de venta de $27.00 y stock de 19 unidades. Actualizar Producto guarda los cambios válidos y regresa al inventario; Cancelar conserva los datos previos.

### 7.2 Confirmación de eliminación

![Captura de pantalla](docs/img/reporte/Captura%20de%20pantalla%202026-12-01%20001922.png)

_Figura 7. Confirmación previa a la eliminación permanente del producto seleccionado._

Eliminar abre una pantalla que identifica el producto y advierte que la acción es permanente. La vista borra el registro únicamente al recibir la confirmación mediante POST. Cancelar y Volver permite regresar al inventario. La eliminación se ejecutó correctamente en la comprobación del 1 de diciembre de 2026.

## 8. Flujo de la aplicación: venta y disponibilidad

### 8.1 Registro de una venta

![Captura de pantalla](docs/img/reporte/Captura%20de%20pantalla%202026-12-01%20001630.png)

_Figura 8. Formulario de cobro: selección del producto y captura de la cantidad._

Desde Vender se accede a /ventas/registrar/. El usuario selecciona un producto y la cantidad. Al confirmar, el servidor compara la cantidad con el stock; si existe disponibilidad, calcula total = precio de venta × cantidad, descuenta las unidades, guarda el producto y la venta y vuelve al inventario.

Por ejemplo, tres lapiceros con precio de $9.00 producen un importe de $27.00. El total se calcula en el servidor usando el precio del producto, no mediante un importe capturado manualmente por el usuario.

### 8.2 Rechazo por stock insuficiente

![Captura de pantalla](docs/img/reporte/Captura%20de%20pantalla%202026-12-01%20001939.png)

_Figura 9. Intento de vender 20 cuadernos cuando el producto tiene 19 unidades disponibles._

La captura muestra el mensaje “Error: Solo tienes 19 en stock.” junto al formulario. Esta respuesta coincide con la validación implementada en ventas/views.py: si la cantidad supera las existencias, se agrega un error al campo cantidad y no se ejecutan los guardados de la venta ni del stock.

## 9. Historial y evidencias de funcionamiento

![Captura de pantalla](docs/img/reporte/Captura%20de%20pantalla%202026-12-01%20001639.png)

_Figura 10. Historial de ventas con detalle de operaciones y totales acumulados._

En /ventas/historial/ se presentan las ventas de la más reciente a la más antigua. Cada fila incluye fecha y hora, nombre del producto, cantidad e importe. Las tarjetas muestran unidades vendidas, ingresos y número de registros de venta. Volver al Inventario regresa a la pantalla principal.

### Consistencia de los datos mostrados

| Registro observado        | Cálculo                                               |
| ------------------------- | ----------------------------------------------------- |
| Lapicero rojo: 3 unidades | 3 × $9.00 = $27.00                                    |
| Cuaderno Raya: 1 unidad   | 1 × $27.00 = $27.00                                   |
| Acumulado de la captura   | 4 unidades, 2 registros de venta y $54.00 de ingresos |

La suma coincide con el resumen mostrado. Los importes representan ingresos por ventas, no utilidad neta. La captura del historial registra operaciones del 30/11/2026 a las 22:50; las demás capturas documentan pantallas de la misma aplicación, sin establecer que todas se tomaron en una única secuencia continua.

### Pruebas automatizadas existentes

| Prueba en el código                            | Resultado que comprueba                                                                      |
| ---------------------------------------------- | -------------------------------------------------------------------------------------------- |
| InventarioModelTest.test_creacion_producto     | Creación de un producto y conservación del nombre y stock inicial.                           |
| VentasFlujoTest.test_venta_descuenta_stock     | Una venta de dos unidades reduce el stock de cinco a tres y crea un registro.                |
| VentasFlujoTest.test_venta_rechazada_sin_stock | Una solicitud de 50 unidades con stock de cinco no cambia las existencias ni crea una venta. |

La ejecución de docker compose exec web python manage.py test concluyó con tres pruebas exitosas en 0.684 s y sin incidencias en la comprobación del sistema.

![Captura de pantalla](docs/img/reporte/Captura%20de%20pantalla%202026-12-01%20003658.png)

_Figura 11. Ejecución satisfactoria de las tres pruebas automatizadas._

## 10. Decisiones, alcance y conclusiones

### Decisiones de desarrollo

La división en inventario y ventas separa las responsabilidades del catálogo y de las operaciones comerciales. El uso del ORM de Django permite expresar las relaciones en Python y administrar los cambios de esquema mediante migraciones. Los formularios reutilizan los campos de los modelos y las plantillas comparten la estructura visual de base.html.

Separar Nginx, Gunicorn/Django y PostgreSQL permite asignar a cada servicio una tarea concreta. Los volúmenes separan los datos persistentes de los contenedores. Los acumulados del historial se calculan con Sum sobre los registros de ventas, mientras que el número de operaciones se obtiene de la lista presentada.

### Integración continua y mejoras pendientes

El flujo de GitHub Actions prepara variables, construye y levanta contenedores, ejecuta pruebas y retira los servicios. El 30 de noviembre de 2026, CI - Pruebas y Docker registró dos ejecuciones exitosas en main (23:14 y 23:26 CST). No incluye entrega automática a un servidor.

Las mejoras identificadas son validar cantidades estrictamente positivas y precios y existencias no negativos; agrupar el guardado de venta y stock en una transacción con control de concurrencia; conservar el nombre histórico del producto eliminado; y añadir pruebas de totales, autenticación y formularios. Estas funciones se presentan como trabajo pendiente.

### Conclusión

Se desarrolló un sistema web que integra el mantenimiento de productos, el registro de ventas y la consulta de resultados. Las capturas documentan la navegación principal, los formularios de alta y edición, la confirmación de eliminación, el cobro, el rechazo por falta de existencias y el historial. La evidencia de Docker muestra los tres servicios activos y PostgreSQL saludable. El proyecto cubre la operación básica de una papelería y dispone de una estructura modular para continuar su desarrollo.

### Fuentes del proyecto y componentes de terceros

Fuentes: README.md, requirements.txt, compose.yaml, Dockerfile, entrypoint.sh, nginx/default.conf, config/, código y pruebas de inventario/ y ventas/, .github/workflows/, entregables.pdf y las once capturas proporcionadas (más un diagrama de arquitectura).

Componentes de terceros: Django, Bootstrap, PostgreSQL, psycopg2, Gunicorn, Nginx, actions/checkout@v4 e imágenes base de Python, PostgreSQL y Nginx. La autoría de estos componentes corresponde a sus respectivos proyectos. No se dispone de información para atribuir otros posibles fragmentos externos.

![Captura de pantalla](docs/img/reporte/Captura%20de%20pantalla%202026-12-01%20161449.png)

_Figura 12. Varias ejecuciones exitosas de CI - Pruebas y Docker en GitHub Actions._
