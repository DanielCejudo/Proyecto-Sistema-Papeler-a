# Sistema de Punto de Venta e Inventario para Papelería

Aplicación web desarrollada en **Django 5** con base de datos **PostgreSQL 15**, servidor de aplicaciones **Gunicorn** y proxy inverso **Nginx**, completamente orquestada mediante **Docker Compose**.

## Arquitectura del Sistema

- **Cliente / Navegador:** Accede vía HTTP en el puerto `80`.
- **Nginx (`nginx:1.25-alpine`):** Proxy inverso que enruta las peticiones dinámicas hacia Gunicorn y sirve directamente los archivos estáticos (`/static/`).
- **Aplicación Web (`Python 3.11` + `Django` + `Gunicorn`):** Gestiona el catálogo de productos, categorías, control de stock y registro de ventas.
- **Base de Datos (`PostgreSQL 15`):** Almacenamiento relacional persistente mediante volúmenes de Docker.

## Requisitos Previos

- [Docker](https://docs.docker.com/get-docker/) y [Docker Compose](https://docs.docker.com/compose/install/) instalados.
- Git para clonar el repositorio.

## Instalación y Despliegue Rápido

1. **Clonar el repositorio:**

   ```bash
   git clone [https://github.com/DanielCejudo/Proyecto-Sistema-Papeler-a.git](https://github.com/DanielCejudo/Proyecto-Sistema-Papeler-a.git)
   cd Proyecto-Sistema-Papeler-a
   ```

2. **Configurar las variables de entorno:**
   Copia la plantilla de ejemplo para generar tu archivo `.env` local:

   ```bash
   # En Linux / macOS / Git Bash:
   cp .env.example .env

   # En Windows (CMD):
   copy .env.example .env
   ```

3. **Construir y levantar los contenedores:**
   ```bash
   docker compose up -d --build
   ```
   _(El contenedor web ejecutará automáticamente las migraciones, recolectará los archivos estáticos y creará el usuario administrador de prueba)._

## Acceso al Sistema y Credenciales de Prueba

Una vez levantados los servicios, abre en tu navegador:

- **Módulo de Inventario:** `http://localhost/inventario/`
- **Módulo de Ventas:** `http://localhost/ventas/registrar/`
- **Panel de Administración:** `http://localhost/admin/`

**Credenciales de acceso (generadas automáticamente desde `.env`):**

- **Usuario:** `admin`
- **Contraseña:** `admin_prueba_2026`

## Ejecución de Pruebas Automatizadas

Para correr la suite de pruebas unitarias dentro del contenedor activo:

```bash
docker compose exec web python manage.py test
```

## Detener el Proyecto

- Para apagar los contenedores conservando los datos:
  ```bash
  docker compose down
  ```
- Para apagar y eliminar los volúmenes de base de datos:
  ```bash
  docker compose down -v
  ```
