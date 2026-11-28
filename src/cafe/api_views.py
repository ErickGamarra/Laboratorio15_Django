from rest_framework import viewsets
from rest_framework.permissions import AllowAny, IsAdminUser, IsAuthenticated

from .models import Pedido, Producto
from .serializers import PedidoSerializer, ProductoSerializer


class ProductoViewSet(viewsets.ModelViewSet):
    """Catálogo de Café Andino: lectura pública, escritura solo para administradores."""
    queryset = Producto.objects.all()
    serializer_class = ProductoSerializer

    def get_permissions(self):
        if self.action in ('list', 'retrieve'):
            return [AllowAny()]
        return [IsAdminUser()]


class PedidoViewSet(viewsets.ReadOnlyModelViewSet):
    """Pedidos: cada cliente ve solo los suyos; el administrador ve todos."""
    serializer_class = PedidoSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        qs = Pedido.objects.select_related('cliente')
        if self.request.user.is_staff:
            return qs
        return qs.filter(cliente__usuario=self.request.user)
