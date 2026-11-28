from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .api_views import PedidoViewSet, ProductoViewSet

router = DefaultRouter()
router.register(r'productos', ProductoViewSet, basename='cafe-producto')
router.register(r'pedidos', PedidoViewSet, basename='cafe-pedido')

urlpatterns = [
    path('', include(router.urls)),
]
