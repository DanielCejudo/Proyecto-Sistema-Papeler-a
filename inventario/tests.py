from django.test import TestCase
from .models import Categoria, Producto

class InventarioModelTest(TestCase):
    def setUp(self):
        self.categoria = Categoria.objects.create(nombre="Papelería General")
        self.producto = Producto.objects.create(
            codigo_barras="TEST-001",
            nombre="Cuaderno Profesional",
            categoria=self.categoria,
            precio_compra=15.00,
            precio_venta=28.00,
            stock=10
        )

    def test_creacion_producto(self):
        self.assertEqual(self.producto.nombre, "Cuaderno Profesional")
        self.assertEqual(self.producto.stock, 10)