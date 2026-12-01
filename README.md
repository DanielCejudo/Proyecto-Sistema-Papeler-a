# Sistema de Punto de Venta e Inventario para Papelería

Aplicación web desarrollada en **Django 5** con base de datos **PostgreSQL**, servidor de aplicaciones **Gunicorn** y proxy inverso **Nginx**, completamente orquestada mediante **Docker Compose**.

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
