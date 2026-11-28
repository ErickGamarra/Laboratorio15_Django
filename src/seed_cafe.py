"""Carga los productos de Café Andino (Laboratorio 15). Uso: python seed_cafe.py"""
import os

import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from cafe.models import Producto  # noqa: E402

PRODUCTOS = [
    ('Café americano', '7.50', 40, True),
    ('Capuchino andino', '9.90', 25, True),
    ('Torta de chocolate', '12.00', 10, True),
    ('Empanada de lomo', '8.50', 0, True),
    ('Chicha morada (temporada)', '6.00', 15, False),
]

for nombre, precio, stock, activo in PRODUCTOS:
    Producto.objects.update_or_create(
        nombre=nombre, defaults={'precio': precio, 'stock': stock, 'activo': activo})
print(f'Productos de Café Andino: {Producto.objects.count()}')
