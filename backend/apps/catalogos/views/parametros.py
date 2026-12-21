"""Controlador REST de los parámetros de operación, solo para el Administrador (CU-01.6, RNF11).

No se crean ni se borran parámetros desde la API: el sistema los trae y el Administrador cambia
su valor (RF50).
"""

from drf_spectacular.utils import extend_schema, extend_schema_view
from rest_framework import mixins, viewsets
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.catalogos.repositories import ParametroRepositorio
from apps.catalogos.serializers import ParametroSerializer, ParametroUpdateSerializer
from apps.catalogos.services import parametros
from common.permisos import ClaveDefinitiva, PuedeConfigurarParametros


@extend_schema_view(
    list=extend_schema(summary="Listar los parámetros (CU-01.6, W31)"),
    partial_update=extend_schema(
        summary="Cambiar el valor de un parámetro (CU-01.6, CA6.1 a CA6.3)",
        description=(
            "Vacío, cero o negativo responde 400 con un mensaje claro. El cambio queda en la "
            "auditoría con el valor anterior y el nuevo."
        ),
        request=ParametroUpdateSerializer,
        responses=ParametroSerializer,
    ),
)
@extend_schema(tags=["Parámetros"])
class ParametroViewSet(mixins.ListModelMixin, viewsets.GenericViewSet):
    http_method_names = ["get", "patch", "head", "options"]
    permission_classes = [IsAuthenticated, ClaveDefinitiva, PuedeConfigurarParametros]
    serializer_class = ParametroSerializer
    lookup_field = "clave"
    lookup_value_regex = r"[a-z0-9_]+"

    def get_queryset(self):
        return ParametroRepositorio.todos()

    def partial_update(self, request, *args, **kwargs):
        parametro = self.get_object()
        entrada = ParametroUpdateSerializer(data=request.data)
        entrada.is_valid(raise_exception=True)
        parametro = parametros.configurar_parametro(
            parametro, entrada.validated_data["valor"], request.user
        )
        return Response(ParametroSerializer(parametro).data)
