"""Controlador REST de vehículos (CU-05.1, RF27).

Solo se listan y se registran. La Oficina registra; el Administrador consulta; la unidad minera
también los lista, sin DNI ni teléfono del conductor, para despachar hacia la oficina (CU-05.2
CA2.6). El historial por vehículo está en `despachos`.
"""

from drf_spectacular.utils import extend_schema, extend_schema_view
from rest_framework import mixins, status, viewsets
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.catalogos.filters import VehiculoFilter
from apps.catalogos.repositories import VehiculoRepositorio
from apps.catalogos.serializers import (
    VehiculoCreateSerializer,
    VehiculoParaElegirSerializer,
    VehiculoSerializer,
)
from apps.catalogos.services import vehiculos
from common.permisos import (
    UNIDAD_MINERA,
    ClaveDefinitiva,
    PuedeRegistrarVehiculos,
    PuedeVerVehiculos,
)

_VERDADERO = {"1", "true", "True", "si", "sí"}


@extend_schema_view(
    list=extend_schema(
        summary="Listar los vehículos (CU-05.1)",
        description=(
            "Paginado de 20. Solo los vigentes; `?incluir_inactivos=true` muestra todos. "
            "Filtros: `titularidad`, `placa` (parte de la placa, escrita como sea)."
        ),
    ),
    create=extend_schema(
        summary="Registrar un vehículo con su conductor (CU-05.1, CA1.1 a CA1.3)",
        description=(
            "Guarda el vehículo y su conductor habitual juntos. La placa se guarda en mayúsculas "
            "y sin espacios ni guiones; repetida, responde 400. Un vehículo que no es propio exige "
            "propietario o empresa."
        ),
        request=VehiculoCreateSerializer,
        responses={201: VehiculoSerializer},
    ),
)
@extend_schema(tags=["Vehículos"])
class VehiculoViewSet(mixins.ListModelMixin, viewsets.GenericViewSet):
    http_method_names = ["get", "post", "head", "options"]
    serializer_class = VehiculoSerializer
    filterset_class = VehiculoFilter

    def get_permissions(self):
        por_accion = PuedeRegistrarVehiculos if self.action == "create" else PuedeVerVehiculos
        return [IsAuthenticated(), ClaveDefinitiva(), por_accion()]

    def get_serializer_class(self):
        usuario = self.request.user
        if usuario.is_authenticated and usuario.tiene_rol(UNIDAD_MINERA):
            return VehiculoParaElegirSerializer
        return VehiculoSerializer

    def get_queryset(self):
        incluir_inactivos = self.request.query_params.get("incluir_inactivos") in _VERDADERO
        consulta = VehiculoRepositorio.vigentes()
        if incluir_inactivos:
            consulta = VehiculoRepositorio.todos()
        return VehiculoRepositorio.con_sus_viajes(consulta).order_by("placa")

    def create(self, request, *args, **kwargs):
        entrada = VehiculoCreateSerializer(data=request.data)
        entrada.is_valid(raise_exception=True)
        vehiculo = vehiculos.registrar_vehiculo(entrada.validated_data, request.user)
        return Response(VehiculoSerializer(vehiculo).data, status=status.HTTP_201_CREATED)
