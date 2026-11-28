from django.conf import settings
from django.db import models


class Empleado(models.Model):
    """Usuario del panel administrativo de UrbanTrend con su perfil."""
    ADMIN = 'ADMIN'
    OPERADOR = 'OPERADOR'
    ROLES = [
        (ADMIN, 'Administrador'),
        (OPERADOR, 'Operador'),
    ]

    usuario = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='empleado',
    )
    nombre = models.CharField(max_length=120)
    dni = models.CharField(max_length=8, unique=True)
    rol = models.CharField(max_length=10, choices=ROLES, default=OPERADOR)

    class Meta:
        db_table = 'panel_empleado'
        verbose_name = 'Empleado'
        verbose_name_plural = 'Empleados'

    def __str__(self):
        return f'{self.nombre} ({self.get_rol_display()})'

    @property
    def es_admin(self):
        return self.rol == self.ADMIN
