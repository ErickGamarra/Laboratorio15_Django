from decimal import Decimal

from django.db import transaction
from django.db.models import F
from rest_framework import serializers

from catalogo.models import Producto

from .models import Cliente, DetallePedido, Pedido

# Cambios de estado permitidos en el panel
TRANSICIONES = {
    'PENDIENTE': {'PAGADO', 'CANCELADO'},
    'PAGADO': {'ENVIADO', 'CANCELADO'},
    'ENVIADO': {'ENTREGADO'},
    'ENTREGADO': set(),
    'CANCELADO': set(),
}


class ClienteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Cliente
        fields = ['id', 'nombre', 'correo']


class ItemSerializer(serializers.Serializer):
    producto = serializers.PrimaryKeyRelatedField(queryset=Producto.objects.all())
    cantidad = serializers.IntegerField()


class DetalleSerializer(serializers.ModelSerializer):
    producto_nombre = serializers.ReadOnlyField(source='producto.nombre')

    class Meta:
        model = DetallePedido
        fields = ['producto', 'producto_nombre', 'cantidad', 'precio_unitario', 'subtotal']


class PedidoPanelSerializer(serializers.ModelSerializer):
    cliente_nombre = serializers.ReadOnlyField(source='cliente.nombre')
    registrado_por = serializers.ReadOnlyField(source='registrado_por.username')
    items = ItemSerializer(many=True, write_only=True, required=False)
    detalles = DetalleSerializer(many=True, read_only=True)

    class Meta:
        model = Pedido
        fields = ['id', 'cliente', 'cliente_nombre', 'estado', 'items', 'detalles',
                  'total', 'registrado_por', 'creado_en']
        # Datos que nunca envía el navegador: los calcula el servidor
        read_only_fields = ['id', 'total', 'registrado_por', 'creado_en']

    # Regla 1: al crear, al menos un ítem, cantidades entre 1 y 50 y stock suficiente
    def validate_items(self, items):
        if self.instance is not None:
            raise serializers.ValidationError('Los ítems de un pedido registrado no se pueden modificar.')
        if not items:
            raise serializers.ValidationError('El pedido debe tener al menos un producto.')
        vistos = set()
        for item in items:
            producto, cantidad = item['producto'], item['cantidad']
            if producto.pk in vistos:
                raise serializers.ValidationError(f'El producto {producto.pk} está repetido.')
            vistos.add(producto.pk)
            if cantidad < 1 or cantidad > 50:
                raise serializers.ValidationError('Cada cantidad debe estar entre 1 y 50.')
            if not producto.activo:
                raise serializers.ValidationError(f'"{producto.nombre}" no está activo.')
            if producto.stock < cantidad:
                raise serializers.ValidationError(
                    f'Stock insuficiente para "{producto.nombre}" (disponible: {producto.stock}).')
        return items

    # Regla 2: solo estados válidos y en el orden del flujo del pedido
    def validate_estado(self, value):
        actual = self.instance.estado if self.instance else None
        if actual is None:
            if value != 'PENDIENTE':
                raise serializers.ValidationError('Un pedido nuevo siempre inicia en PENDIENTE.')
        elif value != actual and value not in TRANSICIONES[actual]:
            raise serializers.ValidationError(f'No se puede pasar de {actual} a {value}.')
        return value

    # Regla 3: el cliente es obligatorio y no se cambia después de registrar
    def validate_cliente(self, value):
        if self.instance is not None and value != self.instance.cliente:
            raise serializers.ValidationError('No se puede cambiar el cliente de un pedido registrado.')
        return value

    def validate(self, attrs):
        if self.instance is None and 'items' not in attrs:
            raise serializers.ValidationError({'items': 'Este campo es requerido.'})
        return attrs

    def create(self, validated_data):
        items = validated_data.pop('items')
        with transaction.atomic():
            pedido = Pedido.objects.create(**validated_data)  # registrado_por llega desde perform_create
            total = Decimal('0.00')
            for item in items:
                producto = Producto.objects.select_for_update().get(pk=item['producto'].pk)
                subtotal = producto.precio * item['cantidad']  # precio de la base de datos
                DetallePedido.objects.create(pedido=pedido, producto=producto, cantidad=item['cantidad'],
                                             precio_unitario=producto.precio, subtotal=subtotal)
                Producto.objects.filter(pk=producto.pk).update(stock=F('stock') - item['cantidad'])
                total += subtotal
            pedido.total = total
            pedido.save(update_fields=['total'])
        return pedido
