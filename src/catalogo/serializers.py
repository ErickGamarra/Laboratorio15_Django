from rest_framework import serializers
from .models import Categoria, Producto

class CategoriaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Categoria
        fields = ['id', 'nombre']


class ProductoSerializer(serializers.ModelSerializer):
    categoria_nombre = serializers.ReadOnlyField(source='categoria.nombre')

    class Meta:
        model = Producto
        fields = ['id', 'nombre', 'precio', 'stock', 'activo', 'categoria', 'categoria_nombre']
        read_only_fields = ['id']

    # Regla 1: nombre obligatorio, de al menos 3 caracteres y sin repetir
    def validate_nombre(self, value):
        nombre = value.strip()
        if len(nombre) < 3:
            raise serializers.ValidationError('El nombre debe tener al menos 3 caracteres.')
        repetido = Producto.objects.filter(nombre__iexact=nombre)
        if self.instance:
            repetido = repetido.exclude(pk=self.instance.pk)
        if repetido.exists():
            raise serializers.ValidationError('Ya existe un producto con ese nombre.')
        return nombre

    # Regla 2: precio estrictamente mayor a cero y con tope razonable
    def validate_precio(self, value):
        if value <= 0:
            raise serializers.ValidationError("El precio del producto debe ser mayor que cero.")
        if value > 5000:
            raise serializers.ValidationError('El precio no puede superar S/ 5000.')
        return value

    # Regla 3: stock dentro del rango que maneja el almacén
    def validate_stock(self, value):
        if value > 10000:
            raise serializers.ValidationError('El stock no puede superar las 10000 unidades.')
        return value
