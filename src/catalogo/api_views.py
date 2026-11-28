from rest_framework import filters, viewsets

from panel.permissions import LecturaEmpleadoEscrituraAdmin

from .models import Categoria, Producto
from .serializers import CategoriaSerializer, ProductoSerializer


class CategoriaViewSet(viewsets.ModelViewSet):
    """Categorías del panel: lectura para empleados, escritura para el administrador."""
    queryset = Categoria.objects.all().order_by('nombre')
    serializer_class = CategoriaSerializer
    permission_classes = [LecturaEmpleadoEscrituraAdmin]


class ProductoViewSet(viewsets.ModelViewSet):
    """
    Controlador RESTful (ViewSet) para la entidad Producto en UrbanTrend.
    Listar y ver: administrador y operador. Crear, editar y eliminar: solo administrador.
    """
    queryset = Producto.objects.all().select_related('categoria').order_by('id')
    serializer_class = ProductoSerializer
    permission_classes = [LecturaEmpleadoEscrituraAdmin]
    filter_backends = [filters.SearchFilter]
    search_fields = ['nombre', 'categoria__nombre']
