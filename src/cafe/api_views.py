from rest_framework import viewsets

from .models import Producto
from .serializers import ProductoSerializer


class ProductoViewSet(viewsets.ModelViewSet):
    """Productos de Café Andino. Usa el permiso por defecto (IsAuthenticated)."""
    queryset = Producto.objects.all()
    serializer_class = ProductoSerializer
