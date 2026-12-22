"""El navegador que recibe los avisos (CU-08.1, RF41)."""

from django.conf import settings
from drf_spectacular.utils import extend_schema
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.notificaciones.permissions import PERMISOS_DE_NOTIFICACIONES
from apps.notificaciones.serializers import ClavePublicaSerializer, SuscripcionSerializer
from apps.notificaciones.services.suscripciones import guardar_suscripcion


@extend_schema(tags=["Notificaciones"])
class SuscripcionPushViewSet(viewsets.GenericViewSet):
    permission_classes = PERMISOS_DE_NOTIFICACIONES
    serializer_class = SuscripcionSerializer

    @extend_schema(summary="Registrar el navegador (CU-08.1)", responses={201: None})
    def create(self, request):
        entrada = SuscripcionSerializer(data=request.data)
        entrada.is_valid(raise_exception=True)
        agente_usuario = request.META.get("HTTP_USER_AGENT", "")
        guardar_suscripcion(entrada.validated_data, request.user, agente_usuario)
        return Response(status=status.HTTP_201_CREATED)

    @extend_schema(summary="Clave pública para suscribirse", responses=ClavePublicaSerializer)
    @action(detail=False, methods=["get"], url_path="clave-publica")
    def clave_publica(self, request):
        return Response({"clave_publica": settings.VAPID_PUBLIC_KEY or None})
