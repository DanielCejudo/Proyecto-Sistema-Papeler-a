from django.test import TestCase
from django.contrib.auth.models import User
from django.urls import reverse
from inventario.models import Categoria, Producto
from .models import Venta

class VentasFlujoTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='cajero', password='password123')
        self.client.login(username='cajero', password='password123')
        cat = Categoria.objects.create(nombre="Escritura")
        self.producto = Producto.objects.create(
            codigo_barras="TEST-002",
            nombre="Pluma Azul",
            categoria=cat,
            precio_compra=3.00,
            precio_venta=8.00,
            stock=5
        )

    def test_venta_descuenta_stock(self):
        self.client.post(reverse('registrar_venta'), {
            'producto': self.producto.id,
            'cantidad': 2
        })
        self.producto.refresh_from_db()
        self.assertEqual(self.producto.stock, 3)
        self.assertEqual(Venta.objects.count(), 1)

    def test_venta_rechazada_sin_stock(self):
        self.client.post(reverse('registrar_venta'), {
            'producto': self.producto.id,
            'cantidad': 50
        })
        self.producto.refresh_from_db()
        self.assertEqual(self.producto.stock, 5)
        self.assertEqual(Venta.objects.count(), 0)