"""Carga categorías, productos y clientes de UrbanTrend para el panel (Laboratorio 15)."""
import os

import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from catalogo.models import Categoria, Producto  # noqa: E402
from pedidos.models import Cliente  # noqa: E402

polos, _ = Categoria.objects.get_or_create(nombre='Polos')
casacas, _ = Categoria.objects.get_or_create(nombre='Casacas y Poleras')
PRODUCTOS = [
    ('Polo Oversize Rebel Classic', '89.90', 20, polos),
    ('Polo Boxy Fit Andes', '69.90', 35, polos),
    ('Hoodie Doggis Street Corp', '159.90', 12, casacas),
    ('Casaca Bomber Lima Night', '219.00', 6, casacas),
    ('Polera Cuello Alto Urban', '129.90', 0, casacas),
]
for nombre, precio, stock, cat in PRODUCTOS:
    Producto.objects.update_or_create(nombre=nombre, defaults={'precio': precio, 'stock': stock, 'categoria': cat})
for nombre, correo in [('Lucía Ramos Vega', 'lucia.ramos@gmail.com'), ('Marco Díaz Soto', 'marco.diaz@gmail.com')]:
    Cliente.objects.get_or_create(correo=correo, defaults={'nombre': nombre})
print(f'Categorías: {Categoria.objects.count()} | Productos: {Producto.objects.count()} | Clientes: {Cliente.objects.count()}')
