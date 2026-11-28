from rest_framework import serializers

from .models import Empleado


class EmpleadoSerializer(serializers.ModelSerializer):
    """Datos públicos del empleado: nunca incluye la contraseña."""
    usuario = serializers.ReadOnlyField(source='usuario.username')
    rol_nombre = serializers.ReadOnlyField(source='get_rol_display')

    class Meta:
        model = Empleado
        fields = ['id', 'usuario', 'nombre', 'rol', 'rol_nombre']
