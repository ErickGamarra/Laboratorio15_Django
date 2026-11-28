from rest_framework import viewsets, filters
from .models import Producto
from .serializers import ProductoSerializer

class ProductoViewSet(viewsets.ModelViewSet):
    """
    Controlador RESTful (ViewSet) para la entidad Producto en UrbanTrend.
    Implementa automáticamente list, create, retrieve, update, partial_update y destroy.
    """
    queryset = Producto.objects.all().select_related('categoria')
    serializer_class = ProductoSerializer
    filter_backends = [filters.SearchFilter]
    search_fields = ['nombre', 'categoria__nombre']
