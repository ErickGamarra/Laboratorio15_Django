from django.db import transaction
from django.db.models import F
from rest_framework import serializers

from .models import Pedido, Producto


class ProductoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Producto
        fields = ['id', 'nombre', 'precio', 'stock', 'activo']


class PedidoSerializer(serializers.ModelSerializer):
    cliente_nombre = serializers.ReadOnlyField(source='cliente.nombre')
    producto_nombre = serializers.ReadOnlyField(source='producto.nombre')

    class Meta:
        model = Pedido
        fields = ['id', 'cliente', 'cliente_nombre', 'producto', 'producto_nombre',
                  'cantidad', 'fecha', 'estado', 'total']
        read_only_fields = fields


class PedidoCrearSerializer(serializers.ModelSerializer):
    """Alta de pedido: el cliente solo envía producto y cantidad; el resto lo decide el servidor."""
    producto = serializers.PrimaryKeyRelatedField(queryset=Producto.objects.all())
    cantidad = serializers.IntegerField()

    class Meta:
        model = Pedido
        fields = ['id', 'producto', 'cantidad', 'estado', 'total']
        read_only_fields = ['id', 'estado', 'total']

    def validate_cantidad(self, value):
        if value < 1 or value > 20:
            raise serializers.ValidationError('La cantidad debe estar entre 1 y 20.')
        return value

    def validate_producto(self, producto):
        if not producto.activo:
            raise serializers.ValidationError('El producto no está activo.')
        if producto.stock == 0:
            raise serializers.ValidationError('El producto no tiene stock.')
        return producto

    def validate(self, attrs):
        usuario = self.context['request'].user
        if not hasattr(usuario, 'cliente_cafe'):
            raise serializers.ValidationError('El usuario no tiene un cliente asociado.')
        if attrs['cantidad'] > attrs['producto'].stock:
            raise serializers.ValidationError(
                {'cantidad': f"Solo hay {attrs['producto'].stock} unidades en stock."})
        return attrs

    def create(self, validated_data):
        producto = validated_data['producto']
        cantidad = validated_data['cantidad']
        with transaction.atomic():
            Producto.objects.filter(pk=producto.pk).update(stock=F('stock') - cantidad)
            return Pedido.objects.create(
                cliente=self.context['request'].user.cliente_cafe,
                producto=producto,
                cantidad=cantidad,
                total=producto.precio * cantidad,  # precio guardado en la base de datos
            )
