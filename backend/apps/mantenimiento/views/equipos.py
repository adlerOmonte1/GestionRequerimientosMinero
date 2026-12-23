"""Controlador REST de los equipos (CU-07.1 CA1.2 y CU-07.8)."""

from drf_spectacular.utils import extend_schema, extend_schema_view
from rest_framework import mixins, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.mantenimiento.filters import EquipoFilter, OrdenFilter
from apps.mantenimiento.permissions import permisos_del_equipo
from apps.mantenimiento.repositories import EquipoRepositorio, OrdenRepositorio
from apps.mantenimiento.serializers import (
    EquipoNuevoSerializer,
    EquipoSerializer,
    OrdenResumenSerializer,
    UbicacionSerializer,
)
from apps.mantenimiento.services import consultas, equipos
from common.reloj import reloj_del_sistema


@extend_schema_view(
    list=extend_schema(summary="Consultar los equipos (CU-07.1)"),
    create=extend_schema(
        summary="Registrar un equipo nuevo (CA1.2)",
        request=EquipoNuevoSerializer,
        responses={201: EquipoSerializer},
    ),
)
@extend_schema(tags=["Mantenimiento"])
class EquipoViewSet(mixins.ListModelMixin, viewsets.GenericViewSet):
    http_method_names = ["get", "post", "head", "options"]
    serializer_class = EquipoSerializer
    filterset_class = EquipoFilter
    lookup_value_regex = r"\d+"

    def get_permissions(self):
        return permisos_del_equipo(self.action)

    def get_queryset(self):
        return EquipoRepositorio.todos()

    def create(self, request, *args, **kwargs):
        entrada = EquipoNuevoSerializer(data=request.data)
        entrada.is_valid(raise_exception=True)
        equipo = equipos.registrar_equipo(entrada.validated_data, request.user)
        return Response(EquipoSerializer(equipo).data, status=status.HTTP_201_CREATED)

    @extend_schema(
        summary="Dónde está cada equipo con orden abierta (CU-07.8)",
        responses=UbicacionSerializer(many=True),
    )
    @action(detail=False, methods=["get"], filterset_class=None)
    def ubicacion(self, request):
        filtro = OrdenFilter(request.query_params, queryset=OrdenRepositorio.abiertas())
        filas = consultas.ubicar_equipos(filtro.qs, reloj_del_sistema.ahora())
        return Response({"results": UbicacionSerializer(filas, many=True).data})

    @extend_schema(
        summary="Todas las órdenes de un equipo (CA8.3)",
        responses=OrdenResumenSerializer(many=True),
    )
    @action(detail=True, methods=["get"], filterset_class=None)
    def historial(self, request, pk=None):
        del_equipo = consultas.listar_ordenes_del_equipo(self.get_object())
        return Response({"results": OrdenResumenSerializer(del_equipo, many=True).data})
