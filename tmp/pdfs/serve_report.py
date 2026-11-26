import os
import sys
import sqlite3
from pathlib import Path

root = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(root))
sys.path.insert(0, str(root / 'venv/Lib/site-packages'))
os.environ['DJANGO_SETTINGS_MODULE'] = 'config.settings'
from django.conf import settings
demo = root / 'tmp/pdfs/demo.sqlite3'
with sqlite3.connect(f'file:{root / "db.sqlite3"}?mode=ro', uri=True) as source:
    with sqlite3.connect(demo) as target:
        source.backup(target)
settings.DATABASES = {'default': {'ENGINE': 'django.db.backends.sqlite3', 'NAME': str(demo)}}
settings.ALLOWED_HOSTS = ['127.0.0.1', 'localhost', 'testserver']
import django
django.setup()
from django.core.management import call_command
from inventario.models import Producto, Categoria
from ventas.models import Venta
from django.db.models import Sum
import json
print(json.dumps({'categorias': Categoria.objects.count(), 'productos': Producto.objects.count(), 'ventas': Venta.objects.count(), 'existencias': Producto.objects.aggregate(n=Sum('stock'))['n'], 'resumen': Venta.objects.aggregate(ingresos=Sum('total'),unidades=Sum('cantidad'))}, default=str), flush=True)
call_command('check')
call_command('makemigrations', check=True, dry_run=True)
from django.core.wsgi import get_wsgi_application
from django.contrib.staticfiles.handlers import StaticFilesHandler
from wsgiref.simple_server import make_server
print('SERVIDOR LISTO 8765', flush=True)
make_server('127.0.0.1', 8765, StaticFilesHandler(get_wsgi_application())).serve_forever()
