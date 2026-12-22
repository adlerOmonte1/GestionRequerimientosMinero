"""Acciones sobre un ítem (CU-02.5 a CU-02.7) y su foto. Cada cambio responde con el ítem."""

from django.http import FileResponse, Http404
from drf_spectacular.utils import extend_schema
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.parsers import JSONParser
from rest_framework.response import Response

from apps.pedidos.parsers import PedidoConFotosParser
from apps.pedidos.permissions import permisos_de
from apps.pedidos.repositories import ItemRepositorio
from apps.pedidos.serializers import (
    AnulacionSerializer,
    EntradaDeLineaDeTiempoSerializer,
    ItemCambiosSerializer,
    ItemSerializer,
    RespuestaSerializer,
)
from apps.pedidos.services import anulacion, consultas, edicion
from apps.pedidos.services.linea_de_tiempo import linea_de_tiempo_del_item


@extend_schema(tags=["Ítems"])
class ItemViewSet(viewsets.GenericViewSet):
    http_method_names = ["get", "post", "patch", "head", "options"]
    parser_classes = [JSONParser, PedidoConFotosParser]
    serializer_class = ItemSerializer
    lookup_value_regex = r"\d+"

    def get_permissions(self):
        return permisos_de(self.action)

    def get_queryset(self):
        return ItemRepositorio.todos()

    @extend_schema(summary="Corregir un ítem (CU-02.5)", request=ItemCambiosSerializer)
    def partial_update(self, request, pk=None):
        entrada = ItemCambiosSerializer(data=request.data, partial=True)
        entrada.is_valid(raise_exception=True)
        cambios = dict(entrada.validated_data)
        item = edicion.editar_item(
            self.get_object(), cambios, request.user, version=cambios.pop("version", None)
        )
        return Response(ItemSerializer(item).data)

    @extend_schema(summary="Anular un ítem (CU-02.6)", request=AnulacionSerializer)
    @action(detail=True, methods=["post"])
    def anular(self, request, pk=None):
        entrada = AnulacionSerializer(data=request.data)
        entrada.is_valid(raise_exception=True)
        item = anulacion.anular_item(
            self.get_object(),
            entrada.validated_data["motivo"],
            request.user,
            version=entrada.validated_data["version"],
        )
        return Response(ItemSerializer(item).data)

    @extend_schema(summary="Responder la consulta (CU-02.7)", request=RespuestaSerializer)
    @action(detail=True, methods=["post"])
    def responder(self, request, pk=None):
        entrada = RespuestaSerializer(data=request.data)
        entrada.is_valid(raise_exception=True)
        item = consultas.responder_consulta(
            self.get_object(),
            entrada.validated_data["respuesta"],
            request.user,
            version=entrada.validated_data["version"],
        )
        return Response(ItemSerializer(item).data)

    @extend_schema(
        summary="Descargar la foto del ítem (ADR-16)", responses={(200, "image/*"): bytes}
    )
    @action(detail=True, methods=["get"])
    def foto(self, request, pk=None):
        item = self.get_object()
        if not item.foto:
            raise Http404
        return FileResponse(item.foto.open("rb"))

    @extend_schema(summary="Línea de tiempo del ítem (CU-09.2)")
    @action(detail=True, methods=["get"])
    def historial(self, request, pk=None):
        entradas = linea_de_tiempo_del_item(self.get_object())
        return Response({"results": EntradaDeLineaDeTiempoSerializer(entradas, many=True).data})
