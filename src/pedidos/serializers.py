from rest_framework import serializers

from .models import Pedido


class PedidoPanelSerializer(serializers.ModelSerializer):
    cliente_nombre = serializers.ReadOnlyField(source='cliente.nombre')
    registrado_por = serializers.ReadOnlyField(source='registrado_por.username')

    class Meta:
        model = Pedido
        fields = ['id', 'cliente', 'cliente_nombre', 'estado', 'total', 'registrado_por', 'creado_en']
