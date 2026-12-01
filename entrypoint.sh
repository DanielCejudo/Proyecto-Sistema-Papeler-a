#!/bin/sh

echo "Aplicando migraciones de base de datos..."
python manage.py makemigrations --noinput
python manage.py migrate --noinput

echo "Recolectando archivos estáticos para Nginx..."
python manage.py collectstatic --noinput

echo "Creando superusuario de prueba si no existe..."
python manage.py shell -c "
from django.contrib.auth import get_user_model;
User = get_user_model();
import os;
username = os.environ.get('DJANGO_SUPERUSER_USERNAME', 'admin');
email = os.environ.get('DJANGO_SUPERUSER_EMAIL', 'admin@papeleria.com');
password = os.environ.get('DJANGO_SUPERUSER_PASSWORD', 'admin1234');
if not User.objects.filter(username=username).exists():
    User.objects.create_superuser(username, email, password);
    print('Superusuario creado:', username);
else:
    print('El superusuario ya existe.');
"

echo "Iniciando servidor Gunicorn..."
exec gunicorn config.wsgi:application --bind 0.0.0.0:8000 --workers 3