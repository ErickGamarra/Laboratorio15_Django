from rest_framework.permissions import SAFE_METHODS, BasePermission


def empleado_de(user):
    return getattr(user, 'empleado', None) if user and user.is_authenticated else None


class EsEmpleado(BasePermission):
    """Usuario autenticado que pertenece al panel (administrador u operador)."""
    message = 'Solo los empleados del panel pueden acceder.'

    def has_permission(self, request, view):
        return empleado_de(request.user) is not None


class EsAdministrador(BasePermission):
    """Solo el perfil administrador."""
    message = 'Esta acción solo la puede realizar un administrador.'

    def has_permission(self, request, view):
        empleado = empleado_de(request.user)
        return empleado is not None and empleado.es_admin


class LecturaEmpleadoEscrituraAdmin(BasePermission):
    """Lectura para cualquier empleado; escritura solo para el administrador."""
    message = 'Su perfil solo tiene permiso de lectura.'

    def has_permission(self, request, view):
        empleado = empleado_de(request.user)
        if empleado is None:
            return False
        return request.method in SAFE_METHODS or empleado.es_admin
