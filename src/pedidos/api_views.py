from decimal import Decimal
from django.db import transaction
from django.db.models import F
from rest_framework import status, viewsets
from rest_framework.decorators import api_view
from rest_framework.response import Response

from catalogo.models import Producto
from panel.permissions import EsAdministrador, EsEmpleado
from .models import Cliente, Pedido, DetallePedido, Pago
from .serializers import ClienteSerializer, PedidoPanelSerializer


class ClienteViewSet(viewsets.ReadOnlyModelViewSet):
    """Clientes para el formulario de ventas del panel (solo lectura)."""
    queryset = Cliente.objects.all().order_by('nombre')
    serializer_class = ClienteSerializer
    permission_classes = [EsEmpleado]


class PedidoPanelViewSet(viewsets.ModelViewSet):
    """
    Pedidos registrados desde el panel de UrbanTrend.
    - Operador: lista, ve, registra y edita solo los pedidos que él registró.
    - Administrador: ve todos y es el único que puede eliminar.
    """
    serializer_class = PedidoPanelSerializer

    def get_permissions(self):
        if self.action == 'destroy':
            return [EsAdministrador()]
        return [EsEmpleado()]

    def get_queryset(self):
        qs = Pedido.objects.select_related('cliente', 'registrado_por').order_by('-id')
        if self.request.user.empleado.es_admin:
            return qs
        return qs.filter(registrado_por=self.request.user)

    def perform_create(self, serializer):
        serializer.save(registrado_por=self.request.user)

@api_view(['POST'])
def crear_pedido(request):
    """
    Vista transaccional para registrar una compra de prendas en UrbanTrend.
    Reglas aplicadas:
    1. transaction.atomic: Si algún paso falla, hace rollback completo.
    2. El precio y el total se calculan en el servidor (Django), nunca del navegador.
    3. Validación y descuento atómico de stock usando expresiones F().
    4. Simulación del pago y actualización del pedido a 'PAGADO'.
    """
    cliente_id = request.data.get('cliente_id')
    items = request.data.get('items', [])
    metodo_pago = request.data.get('metodo_pago', 'TARJETA')

    if not cliente_id or not items:
        return Response(
            {"error": "Debe proporcionar cliente_id y al menos un producto en items."},
            status=status.HTTP_400_BAD_REQUEST
        )

    try:
        cliente = Cliente.objects.get(id=cliente_id)
    except Cliente.DoesNotExist:
        return Response(
            {"error": "El cliente especificado no existe."},
            status=status.HTTP_404_NOT_FOUND
        )

    try:
        with transaction.atomic():
            # 1. Crear el Pedido preliminar
            pedido = Pedido.objects.create(
                cliente=cliente,
                estado='PENDIENTE',
                total=Decimal('0.00')
            )

            total_acumulado = Decimal('0.00')

            for item in items:
                prod_id = item.get('producto_id')
                cantidad = int(item.get('cantidad', 0))

                if cantidad <= 0:
                    raise ValueError(f"La cantidad para el producto ID {prod_id} debe ser mayor a cero.")

                # Bloquear la fila para evitar condiciones de carrera (concurrencia)
                try:
                    producto = Producto.objects.select_for_update().get(id=prod_id, activo=True)
                except Producto.DoesNotExist:
                    raise ValueError(f"El producto con ID {prod_id} no existe o no está activo.")

                # Regla de negocio: Validar stock disponible
                if producto.stock < cantidad:
                    raise ValueError(
                        f"Stock insuficiente para '{producto.nombre}'. Disponible: {producto.stock}, Solicitado: {cantidad}"
                    )

                # Descuento atómico de stock directamente en BD con F()
                Producto.objects.filter(id=prod_id).update(stock=F('stock') - cantidad)

                # El precio se toma SIEMPRE de la base de datos
                precio_oficial = producto.precio
                subtotal = precio_oficial * cantidad
                total_acumulado += subtotal

                DetallePedido.objects.create(
                    pedido=pedido,
                    producto=producto,
                    cantidad=cantidad,
                    precio_unitario=precio_oficial,
                    subtotal=subtotal
                )

            # 2. Guardar el total calculado en el servidor
            pedido.total = total_acumulado
            pedido.save()

            # 3. Pago simulado: Registrar Pago y cambiar estado a PAGADO
            pago = Pago.objects.create(
                pedido=pedido,
                monto=total_acumulado,
                metodo=metodo_pago,
                estado='COMPLETADO',
                referencia_transaccion=f"SIM-PAY-{pedido.id}-OK"
            )

            pedido.estado = 'PAGADO'
            pedido.save()

        # Éxito: Código 201 Created
        return Response({
            "mensaje": "Pedido registrado y pagado con éxito.",
            "pedido_id": pedido.id,
            "estado": pedido.estado,
            "total": str(pedido.total),
            "pago_id": pago.id,
            "referencia_pago": pago.referencia_transaccion
        }, status=status.HTTP_201_CREATED)

    except ValueError as e:
        # Fallo de regla de negocio / stock: Rollback automático y Código 400
        return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)
    except Exception as e:
        return Response(
            {"error": f"Error inesperado al procesar la compra: {str(e)}"},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )
