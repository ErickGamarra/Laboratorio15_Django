from django.urls import path, include
from rest_framework.routers import DefaultRouter

from catalogo.api_views import CategoriaViewSet, ProductoViewSet
from pedidos.api_views import ClienteViewSet, PedidoPanelViewSet, crear_pedido
from store.api_views import PrendaViewSet, PedidoReadOnlyViewSet
from logistics.api_views import MaterialViewSet, ProveedorViewSet, OrdenDespachoReadOnlyViewSet

# Router centralizado para todos los recursos de la API REST
router = DefaultRouter()

# Recursos de la App Catalogo (Laboratorio 14)
router.register(r'productos', ProductoViewSet, basename='producto')

# Panel administrativo (Laboratorio 15)
router.register(r'categorias', CategoriaViewSet, basename='categoria')
router.register(r'ventas', PedidoPanelViewSet, basename='venta')
router.register(r'clientes', ClienteViewSet, basename='cliente')

# Recursos de la App Principal (store)
router.register(r'prendas', PrendaViewSet, basename='prenda')
router.register(r'pedidos', PedidoReadOnlyViewSet, basename='pedido')

# Recursos de la Investigación Propia (logistics)
router.register(r'materiales', MaterialViewSet, basename='material')
router.register(r'proveedores', ProveedorViewSet, basename='proveedor')
router.register(r'despachos', OrdenDespachoReadOnlyViewSet, basename='despacho')

urlpatterns = [
    # Endpoint transaccional de compra segura (Ejercicio 8)
    path('pedidos/crear/', crear_pedido, name='crear_pedido'),
    path('', include(router.urls)),
]
