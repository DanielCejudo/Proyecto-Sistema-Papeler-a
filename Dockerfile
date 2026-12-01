FROM python:3.11-slim

# Evita archivos .pyc y muestra los logs en tiempo real
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

# Instala dependencias del sistema necesarias para PostgreSQL
RUN apt-get update && apt-get install -y \
    libpq-dev \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Instala las librerías de Python
COPY requirements.txt /app/
RUN pip install --no-cache-dir -r requirements.txt

# Copia el código de tu proyecto
COPY . /app/

# Convierte saltos de línea de Windows (CRLF) a Linux (LF) y da permisos de ejecución
RUN sed -i 's/\r$//g' /app/entrypoint.sh && chmod +x /app/entrypoint.sh

# Arranca el script que ejecuta migraciones, staticfiles, superusuario y Gunicorn
ENTRYPOINT ["/app/entrypoint.sh"]