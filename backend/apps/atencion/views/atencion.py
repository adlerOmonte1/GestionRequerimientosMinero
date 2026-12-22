"""Acciones de la oficina sobre un ítem (CU-04.1 a CU-04.6). Cada una responde con el ítem como
quedó; la pantalla vuelve a pedir el pedido porque la atención parcial crea otra línea."""

from drf_spectacular.utils import extend_schema
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.atencion.permissions import permisos_de_atencion
from apps.atencion.serializers import (
    AsignacionSerializer,
    ComentarioSerializer,
    CompraSerializer,
    DecisionSerializer,
)
from apps.atencion.services import compras, decisiones, reevaluacion
from apps.pedidos.repositories import ItemRepositorio
from apps.pedidos.serializers import ItemSerializer


def _cuerpo_y_version(request, serializer_class) -> tuple[dict, int]:
    """El cuerpo ya validado, con la versión aparte (RN22)."""
    entrada = serializer_class(data=request.data)
    entrada.is_valid(raise_exception=True)
    cuerpo = dict(entrada.validated_data)
    return cuerpo, cuerpo.pop("version")


@extend_schema(tags=["Atención"])
class AtencionDeItemViewSet(viewsets.GenericViewSet):
    serializer_class = ItemSerializer
    lookup_value_regex = r"\d+"

    def get_permissions(self):
        return permisos_de_atencion()

    def get_queryset(self):
        return ItemRepositorio.todos()

    @extend_schema(summary="Decidir la atención (CU-04.1)", request=DecisionSerializer)
    @action(detail=True, methods=["post"])
    def decidir(self, request, pk=None):
        cuerpo, version = _cuerpo_y_version(request, DecisionSerializer)
        item = decisiones.decidir_atencion(self.get_object(), cuerpo, request.user, version=version)
        return Response(ItemSerializer(item).data)

    @extend_schema(summary="Asignar responsables (CU-04.2)", request=AsignacionSerializer)
    @action(detail=True, methods=["post"])
    def asignar(self, request, pk=None):
        cuerpo, version = _cuerpo_y_version(request, AsignacionSerializer)
        item = compras.asignar_responsables(
            self.get_object(), cuerpo["responsables"], request.user, version=version
        )
        return Response(ItemSerializer(item).data)

    @extend_schema(summary="Marcar como comprado (CU-04.3)", request=CompraSerializer)
    @action(detail=True, methods=["post"], url_path="marcar-comprado")
    def marcar_comprado(self, request, pk=None):
        cuerpo, version = _cuerpo_y_version(request, CompraSerializer)
        item = compras.marcar_comprado(self.get_object(), cuerpo, request.user, version=version)
        return Response(ItemSerializer(item).data)

    @extend_schema(summary="Revertir la decisión (RN25)", request=ComentarioSerializer)
    @action(detail=True, methods=["post"])
    def revertir(self, request, pk=None):
        cuerpo, version = _cuerpo_y_version(request, ComentarioSerializer)
        item = reevaluacion.revertir_decision(
            self.get_object(), cuerpo["comentario"], request.user, version=version
        )
        return Response(ItemSerializer(item).data)

    @extend_schema(summary="Reevaluar un no enviado (CU-04.5)", request=ComentarioSerializer)
    @action(detail=True, methods=["post"])
    def reevaluar(self, request, pk=None):
        cuerpo, version = _cuerpo_y_version(request, ComentarioSerializer)
        item = reevaluacion.reevaluar_no_enviado(
            self.get_object(), cuerpo["comentario"], request.user, version=version
        )
        return Response(ItemSerializer(item).data)
