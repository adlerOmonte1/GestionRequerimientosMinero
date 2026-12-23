"""Controlador REST de despachos · HU05 y HU06 · tabla de rutas de la API. No tiene reglas de
negocio: valida el formato, llama al servicio y devuelve el despacho releído."""

from drf_spectacular.utils import extend_schema, extend_schema_view
from rest_framework import mixins, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.despachos.filters import DespachoFilter
from apps.despachos.permissions import permisos_del_despacho
from apps.despachos.repositories import DespachoRepositorio
from apps.despachos.serializers import (
    AnulacionDeDespachoSerializer,
    DespachoCompletoSerializer,
    DespachoCreateSerializer,
    DespachoResumenSerializer,
    GuiaSerializer,
    RecepcionSerializer,
    ReposicionSerializer,
    SalidaSerializer,
)
from apps.despachos.serializers.excel import COLUMNAS_DE_DESPACHOS, escribir_fila_de_despacho
from apps.despachos.services import anulacion, recepcion, registro, reposicion, salida
from common.exportacion import ExportaAExcel


@extend_schema_view(
    list=extend_schema(
        summary="Consultar los despachos (CU-05.2)",
        description="Paginado de 20, el que salió último primero. Filtros `estado` y `sentido`.",
    ),
    retrieve=extend_schema(summary="Ver un despacho con su carga (W18)"),
    create=extend_schema(
        summary="Registrar un despacho (CU-05.2 y CU-07.4)",
        description=(
            "Los ítems salen del almacén y los equipos cambian de etapa. Enviar menos de lo que "
            "hay divide la línea (RN23). La unidad minera solo envía hacia la oficina."
        ),
        request=DespachoCreateSerializer,
        responses={201: DespachoCompletoSerializer},
    ),
)
@extend_schema(tags=["Despachos"])
class DespachoViewSet(
    ExportaAExcel, mixins.ListModelMixin, mixins.RetrieveModelMixin, viewsets.GenericViewSet
):
    nombre_del_archivo = "despachos"
    columnas_de_excel = COLUMNAS_DE_DESPACHOS
    escribir_fila_de_excel = staticmethod(escribir_fila_de_despacho)
    http_method_names = ["get", "post", "head", "options"]
    filterset_class = DespachoFilter
    lookup_field = "codigo"
    lookup_value_regex = r"DES-\d{4}-\d{5}"

    def get_permissions(self):
        return permisos_del_despacho(self.action)

    def get_queryset(self):
        return DespachoRepositorio.todos()

    def get_serializer_class(self):
        if self.action == "list":
            return DespachoResumenSerializer
        return DespachoCompletoSerializer

    def _responder_con_el_detalle(self, despacho, codigo_http=status.HTTP_200_OK):
        """El despacho releído, para que la pantalla muestre lo que quedó."""
        actualizado = DespachoRepositorio.todos().get(pk=despacho.pk)
        cuerpo = DespachoCompletoSerializer(actualizado, context=self.get_serializer_context()).data
        return Response(cuerpo, status=codigo_http)

    def _validar_cuerpo(self, serializer_class) -> dict:
        entrada = serializer_class(data=self.request.data)
        entrada.is_valid(raise_exception=True)
        return entrada.validated_data

    def create(self, request, *args, **kwargs):
        cuerpo = self._validar_cuerpo(DespachoCreateSerializer)
        despacho = registro.registrar_despacho(cuerpo, request.user)
        return self._responder_con_el_detalle(despacho, status.HTTP_201_CREATED)

    @extend_schema(summary="Datos de la guía de despacho (CU-05.3)", responses=GuiaSerializer)
    @action(detail=True, methods=["get"])
    def guia(self, request, codigo=None):
        guia = GuiaSerializer(self.get_object(), context=self.get_serializer_context())
        return Response(guia.data)

    @extend_schema(
        summary="Ajustar la fecha y hora de salida (CU-05.2 CA2.8)",
        request=SalidaSerializer,
        responses=DespachoCompletoSerializer,
    )
    @action(detail=True, methods=["post"], url_path="confirmar-salida")
    def confirmar_salida(self, request, codigo=None):
        cuerpo = self._validar_cuerpo(SalidaSerializer)
        despacho = salida.ajustar_salida(
            self.get_object(), cuerpo["fecha_hora_salida"], request.user, version=cuerpo["version"]
        )
        return self._responder_con_el_detalle(despacho)

    @extend_schema(
        summary="Confirmar la recepción o pedir una reposición (CU-06.1 y CU-06.3)",
        description=(
            "Con `lineas`, anota cómo llegó cada una (`version` del despacho). Con `reponer` (id "
            "del ítem observado), crea la línea de reposición y responde 201."
        ),
        request=RecepcionSerializer,
        responses=DespachoCompletoSerializer,
    )
    @action(detail=True, methods=["post"])
    def recepcion(self, request, codigo=None):
        despacho = self.get_object()
        if "reponer" in request.data:
            cuerpo = self._validar_cuerpo(ReposicionSerializer)
            reposicion.solicitar_reposicion(despacho, cuerpo["reponer"], request.user)
            return self._responder_con_el_detalle(despacho, status.HTTP_201_CREATED)
        cuerpo = self._validar_cuerpo(RecepcionSerializer)
        recepcion.confirmar_recepcion(
            despacho, cuerpo["lineas"], request.user, version=cuerpo["version"]
        )
        return self._responder_con_el_detalle(despacho)

    @extend_schema(
        summary="Anular un despacho sin recepciones (CU-05.5)",
        request=AnulacionDeDespachoSerializer,
        responses=DespachoCompletoSerializer,
    )
    @action(detail=True, methods=["post"])
    def anular(self, request, codigo=None):
        cuerpo = self._validar_cuerpo(AnulacionDeDespachoSerializer)
        despacho = anulacion.anular_despacho(
            self.get_object(), cuerpo["motivo"], request.user, version=cuerpo["version"]
        )
        return self._responder_con_el_detalle(despacho)
