"""La bandeja de la oficina, la lectura de un pedido y los listados de ítems atendidos
(CU-03.1, CU-03.2, CU-04.2 y CU-04.5)."""

from drf_spectacular.utils import extend_schema
from rest_framework import generics
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.atencion.filters import ItemAtendidoFilter
from apps.atencion.permissions import permisos_de_atencion
from apps.atencion.repositories import BandejaRepositorio, ItemsAtendidosRepositorio
from apps.atencion.serializers import BandejaSerializer, ItemAtendidoSerializer
from apps.atencion.services import lectura
from apps.pedidos.repositories import PedidoRepositorio
from apps.pedidos.serializers import PedidoDetalleSerializer


class BandejaView(APIView):
    """`GET /api/v1/pedidos/bandeja/` — W11."""

    def get_permissions(self):
        return permisos_de_atencion()

    @extend_schema(
        tags=["Atención"], summary="Bandeja de pendientes (CU-03.1)", responses=BandejaSerializer
    )
    def get(self, request):
        return Response(BandejaSerializer(BandejaRepositorio.grupos()).data)


class MarcarLeidoView(generics.GenericAPIView):
    """`POST /api/v1/pedidos/{codigo}/leido/` — responde el detalle del pedido."""

    serializer_class = PedidoDetalleSerializer
    lookup_field = "codigo"

    def get_permissions(self):
        return permisos_de_atencion()

    def get_queryset(self):
        return PedidoRepositorio.todos()

    @extend_schema(tags=["Atención"], summary="Registrar la lectura (CU-03.2)", request=None)
    def post(self, request, codigo):
        pedido = lectura.marcar_leido(self.get_object(), request.user)
        leido = PedidoRepositorio.todos().get(pk=pedido.pk)
        return Response(PedidoDetalleSerializer(leido, context={"request": request}).data)


class ItemsAtendidosView(generics.ListAPIView):
    """`GET /api/v1/items/` — filtros `estado` y `mis_encargos` (W12 y W13). Paginado de 20."""

    serializer_class = ItemAtendidoSerializer
    filterset_class = ItemAtendidoFilter

    def get_permissions(self):
        return permisos_de_atencion()

    def get_queryset(self):
        return ItemsAtendidosRepositorio.todos()

    @extend_schema(tags=["Atención"], summary="Ítems atendidos (CU-04.5, CA5.2)")
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)


class ProveedoresView(APIView):
    """`GET /api/v1/items/proveedores/` — sugerencias (CA3.3)."""

    def get_permissions(self):
        return permisos_de_atencion()

    @extend_schema(
        tags=["Atención"],
        summary="Proveedores ya usados (CU-04.3)",
        responses={200: {"type": "array", "items": {"type": "string"}}},
    )
    def get(self, request):
        return Response(list(ItemsAtendidosRepositorio.proveedores_usados()))
