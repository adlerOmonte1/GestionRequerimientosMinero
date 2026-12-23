"""La bandeja (CU-08.2, RF42). Cada quien ve y marca solo lo suyo: lo ajeno responde 404."""

from drf_spectacular.utils import extend_schema, extend_schema_view
from rest_framework import mixins, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.notificaciones.filters import NotificacionFilter
from apps.notificaciones.permissions import PERMISOS_DE_NOTIFICACIONES
from apps.notificaciones.repositories import NotificacionRepositorio
from apps.notificaciones.serializers import MarcadasSerializer, NotificacionSerializer
from apps.notificaciones.services import bandeja


@extend_schema_view(
    list=extend_schema(
        summary="Ver la bandeja (CU-08.2, CA2.1)",
        description="Paginada de 20, de la más reciente a la más antigua. `?leida=false`.",
    )
)
@extend_schema(tags=["Notificaciones"])
class NotificacionViewSet(mixins.ListModelMixin, viewsets.GenericViewSet):
    permission_classes = PERMISOS_DE_NOTIFICACIONES
    serializer_class = NotificacionSerializer
    filterset_class = NotificacionFilter
    lookup_value_regex = r"\d+"

    def get_queryset(self):
        return NotificacionRepositorio.del_usuario(self.request.user.pk)

    @extend_schema(summary="Marcar una como leída (CA2.2)", request=None)
    @action(detail=True, methods=["post"])
    def leida(self, request, pk=None):
        notificacion = bandeja.marcar_leida(self.get_object())
        return Response(NotificacionSerializer(notificacion).data)

    @extend_schema(
        summary="Marcar todas como leídas (CA2.3)", request=None, responses=MarcadasSerializer
    )
    @action(detail=False, methods=["post"], url_path="marcar-todas")
    def marcar_todas(self, request):
        return Response({"marcadas": bandeja.marcar_todas_como_leidas(request.user)})
