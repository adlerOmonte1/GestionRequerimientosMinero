"""Controlador REST de las órdenes de mantenimiento (CU-07.1 a CU-07.3, CU-07.6 y CU-07.7). Sin
`DELETE`: una orden se cierra (RN19)."""

from django.http import FileResponse, Http404
from drf_spectacular.utils import extend_schema, extend_schema_view
from rest_framework import mixins, status, viewsets
from rest_framework.decorators import action
from rest_framework.parsers import JSONParser, MultiPartParser
from rest_framework.response import Response

from apps.mantenimiento.filters import OrdenFilter
from apps.mantenimiento.permissions import permisos_de_la_orden
from apps.mantenimiento.repositories import OrdenRepositorio
from apps.mantenimiento.serializers import (
    BajaSerializer,
    CambioDeEtapaSerializer,
    FallaNuevaSerializer,
    OrdenDetalleSerializer,
    OrdenResumenSerializer,
    TiemposSerializer,
)
from apps.mantenimiento.serializers.excel import COLUMNAS_DE_ORDENES, escribir_fila_de_orden
from apps.mantenimiento.services import consultas, ordenes, tiempos
from common.exportacion import ExportaAExcel
from common.reloj import reloj_del_sistema


@extend_schema_view(
    list=extend_schema(
        summary="Consultar las órdenes (CU-07.8)",
        description=(
            "Paginado de 20: abiertas primero y, entre ellas, las que detienen la operación "
            "(CA1.4). Filtros `situacion`, `estado` y `tipo_equipo`."
        ),
    ),
    retrieve=extend_schema(summary="Ver una orden con su línea de tiempo (CA2.5)"),
    create=extend_schema(
        summary="Reportar la falla de un equipo (CU-07.1)",
        description="Con foto, `multipart/form-data` con los mismos campos.",
        request=FallaNuevaSerializer,
        responses={201: OrdenDetalleSerializer},
    ),
)
@extend_schema(tags=["Mantenimiento"])
class OrdenViewSet(
    ExportaAExcel, mixins.ListModelMixin, mixins.RetrieveModelMixin, viewsets.GenericViewSet
):
    nombre_del_archivo = "ordenes"
    columnas_de_excel = COLUMNAS_DE_ORDENES
    escribir_fila_de_excel = staticmethod(escribir_fila_de_orden)
    http_method_names = ["get", "post", "head", "options"]
    parser_classes = [JSONParser, MultiPartParser]
    filterset_class = OrdenFilter
    lookup_field = "codigo"
    lookup_value_regex = r"MAN-\d{4}-\d{5}"

    def get_permissions(self):
        return permisos_de_la_orden(self.action)

    def get_queryset(self):
        return consultas.listar_ordenes()

    def get_serializer_class(self):
        if self.action == "list":
            return OrdenResumenSerializer
        return OrdenDetalleSerializer

    def _responder_con_el_detalle(self, orden, codigo_http=status.HTTP_200_OK):
        """La orden releída con su línea de tiempo, para que la pantalla muestre lo que quedó."""
        actualizada = OrdenRepositorio.todas().get(pk=orden.pk)
        cuerpo = OrdenDetalleSerializer(actualizada, context=self.get_serializer_context()).data
        return Response(cuerpo, status=codigo_http)

    def _validar_cuerpo(self, serializer_class) -> dict:
        entrada = serializer_class(data=self.request.data)
        entrada.is_valid(raise_exception=True)
        return entrada.validated_data

    def create(self, request, *args, **kwargs):
        cuerpo = self._validar_cuerpo(FallaNuevaSerializer)
        orden = ordenes.reportar_falla(cuerpo, request.user)
        return self._responder_con_el_detalle(orden, status.HTTP_201_CREATED)

    @extend_schema(
        summary="Registrar una etapa: taller, recojo, almacén o resuelta en la mina",
        request=CambioDeEtapaSerializer,
        responses=OrdenDetalleSerializer,
    )
    @action(detail=True, methods=["post"], url_path="cambiar-etapa")
    def cambiar_etapa(self, request, codigo=None):
        cuerpo = self._validar_cuerpo(CambioDeEtapaSerializer)
        orden = ordenes.cambiar_etapa(
            self.get_object(), cuerpo, request.user, version=cuerpo["version"]
        )
        return self._responder_con_el_detalle(orden)

    @extend_schema(
        summary="Dar de baja el equipo (CU-07.6)",
        request=BajaSerializer,
        responses=OrdenDetalleSerializer,
    )
    @action(detail=True, methods=["post"], url_path="dar-de-baja")
    def dar_de_baja(self, request, codigo=None):
        cuerpo = self._validar_cuerpo(BajaSerializer)
        orden = ordenes.dar_de_baja(
            self.get_object(), cuerpo, request.user, version=cuerpo["version"]
        )
        return self._responder_con_el_detalle(orden)

    @extend_schema(summary="Tiempos por etapa (CU-07.7)", responses=TiemposSerializer)
    @action(detail=True, methods=["get"])
    def tiempos(self, request, codigo=None):
        medidos = tiempos.medir_tiempos_de_la_orden(self.get_object(), reloj_del_sistema.ahora())
        return Response(TiemposSerializer(medidos).data)

    @extend_schema(summary="Descargar la foto de la falla", responses={(200, "image/*"): bytes})
    @action(detail=True, methods=["get"])
    def foto(self, request, codigo=None):
        orden = self.get_object()
        if not orden.foto:
            raise Http404
        return FileResponse(orden.foto.open("rb"))
