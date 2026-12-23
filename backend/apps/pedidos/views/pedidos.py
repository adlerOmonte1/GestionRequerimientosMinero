"""Controlador REST de pedidos (CU-02.1 a CU-02.8, CU-09.2). Sin `DELETE`: se anula (RN19)."""

from drf_spectacular.utils import extend_schema, extend_schema_view
from rest_framework import mixins, status, viewsets
from rest_framework.decorators import action
from rest_framework.parsers import JSONParser
from rest_framework.response import Response

from apps.pedidos.filters import PedidoFilter
from apps.pedidos.parsers import PedidoConFotosParser
from apps.pedidos.permissions import permisos_de
from apps.pedidos.repositories import PedidoRepositorio
from apps.pedidos.serializers import (
    AnulacionSerializer,
    EntradaDeLineaDeTiempoSerializer,
    ItemsNuevosSerializer,
    PedidoDetalleSerializer,
    PedidoNuevoSerializer,
    PedidoResumenSerializer,
)
from apps.pedidos.serializers.excel import COLUMNAS_DE_PEDIDOS, escribir_fila_de_pedido
from apps.pedidos.services import anulacion, edicion, registro
from apps.pedidos.services.linea_de_tiempo import linea_de_tiempo_del_pedido
from common.exportacion import ExportaAExcel


@extend_schema_view(
    list=extend_schema(
        summary="Consultar los pedidos (CU-02.8)",
        description="Paginado de 20, del más reciente al más antiguo. Ven todos los perfiles.",
    ),
    retrieve=extend_schema(summary="Ver un pedido con sus ítems (CU-02.8, CA8.2)"),
    create=extend_schema(
        summary="Registrar un pedido (CU-02.1, CU-02.3 y CU-02.4)",
        description=(
            "201 la primera vez; 200 con el mismo pedido si el `uuid_cliente` ya se envió. Con "
            "fotos, `multipart/form-data`: campo `pedido` (JSON) y `foto_0`, `foto_1`…"
        ),
        request=PedidoNuevoSerializer,
        responses={201: PedidoDetalleSerializer, 200: PedidoDetalleSerializer},
    ),
)
@extend_schema(tags=["Pedidos"])
class PedidoViewSet(
    ExportaAExcel, mixins.ListModelMixin, mixins.RetrieveModelMixin, viewsets.GenericViewSet
):
    nombre_del_archivo = "pedidos"
    columnas_de_excel = COLUMNAS_DE_PEDIDOS
    escribir_fila_de_excel = staticmethod(escribir_fila_de_pedido)
    http_method_names = ["get", "post", "head", "options"]
    parser_classes = [JSONParser, PedidoConFotosParser]
    filterset_class = PedidoFilter
    lookup_field = "codigo"
    lookup_value_regex = r"PED-\d{4}-\d{5}"

    def get_permissions(self):
        return permisos_de(self.action)

    def get_queryset(self):
        return PedidoRepositorio.todos()

    def get_serializer_class(self):
        if self.action == "list":
            return PedidoResumenSerializer
        return PedidoDetalleSerializer

    def _responder_con_el_detalle(self, pedido, codigo_http=status.HTTP_200_OK):
        """El pedido releído con sus ítems, para que la pantalla muestre lo que quedó."""
        actualizado = PedidoRepositorio.todos().get(pk=pedido.pk)
        cuerpo = PedidoDetalleSerializer(actualizado, context=self.get_serializer_context()).data
        return Response(cuerpo, status=codigo_http)

    def create(self, request, *args, **kwargs):
        entrada = PedidoNuevoSerializer(data=request.data)
        entrada.is_valid(raise_exception=True)
        pedido, creado = registro.registrar_pedido(entrada.validated_data, request.user)
        codigo_http = status.HTTP_201_CREATED if creado else status.HTTP_200_OK
        return self._responder_con_el_detalle(pedido, codigo_http)

    @extend_schema(summary="Agregar ítems (CU-02.5)", request=ItemsNuevosSerializer)
    @action(detail=True, methods=["post"], url_path="agregar-items")
    def agregar_items(self, request, codigo=None):
        entrada = ItemsNuevosSerializer(data=request.data)
        entrada.is_valid(raise_exception=True)
        pedido = self.get_object()
        edicion.agregar_items(pedido, entrada.validated_data.get("items"), request.user)
        return self._responder_con_el_detalle(pedido, status.HTTP_201_CREATED)

    @extend_schema(summary="Anular el pedido completo (CU-02.6)", request=AnulacionSerializer)
    @action(detail=True, methods=["post"])
    def anular(self, request, codigo=None):
        entrada = AnulacionSerializer(data=request.data)
        entrada.is_valid(raise_exception=True)
        pedido = self.get_object()
        anulacion.anular_pedido(
            pedido,
            entrada.validated_data["motivo"],
            request.user,
            version=entrada.validated_data["version"],
        )
        return self._responder_con_el_detalle(pedido)

    @extend_schema(summary="Línea de tiempo del pedido (CU-09.2)")
    @action(detail=True, methods=["get"])
    def historial(self, request, codigo=None):
        entradas = linea_de_tiempo_del_pedido(self.get_object())
        return Response({"results": EntradaDeLineaDeTiempoSerializer(entradas, many=True).data})
