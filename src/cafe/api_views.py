from rest_framework import mixins, viewsets
from rest_framework.permissions import AllowAny, IsAdminUser, IsAuthenticated

from .models import Pedido, Producto
from .serializers import PedidoCrearSerializer, PedidoSerializer, ProductoSerializer


class ProductoViewSet(viewsets.ModelViewSet):
    """Catálogo de Café Andino: lectura pública, escritura solo para administradores."""
    queryset = Producto.objects.all()
    serializer_class = ProductoSerializer

    def get_permissions(self):
        if self.action in ('list', 'retrieve'):
            return [AllowAny()]
        return [IsAdminUser()]


class PedidoViewSet(mixins.CreateModelMixin, viewsets.ReadOnlyModelViewSet):
    """Pedidos: cada cliente ve y crea solo los suyos; el administrador ve todos."""
    permission_classes = [IsAuthenticated]

    def get_serializer_class(self):
        if self.action == 'create':
            return PedidoCrearSerializer
        return PedidoSerializer

    def get_queryset(self):
        qs = Pedido.objects.select_related('cliente')
        if self.request.user.is_staff:
            return qs
        return qs.filter(cliente__usuario=self.request.user)
