from rest_framework import status
from rest_framework.authtoken.models import Token
from rest_framework.authtoken.views import ObtainAuthToken
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response

from .permissions import EsEmpleado
from .serializers import EmpleadoSerializer


class PanelLoginView(ObtainAuthToken):
    """POST /api/panel/login/: verifica el hash de la contraseña y entrega el token del empleado."""

    def post(self, request, *args, **kwargs):
        serializer = self.serializer_class(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)  # 400 si las credenciales no son válidas
        user = serializer.validated_data['user']
        if not hasattr(user, 'empleado'):
            return Response({'detail': 'El usuario no pertenece al panel de UrbanTrend.'},
                            status=status.HTTP_403_FORBIDDEN)
        token, _ = Token.objects.get_or_create(user=user)
        return Response({'token': token.key, 'empleado': EmpleadoSerializer(user.empleado).data})


@api_view(['POST'])
@permission_classes([EsEmpleado])
def panel_logout(request):
    """POST /api/panel/logout/: borra el token en el servidor."""
    if isinstance(request.auth, Token):
        request.auth.delete()
    return Response(status=status.HTTP_204_NO_CONTENT)


@api_view(['GET'])
@permission_classes([EsEmpleado])
def perfil(request):
    """GET /api/panel/perfil/: datos del empleado autenticado."""
    return Response(EmpleadoSerializer(request.user.empleado).data)
