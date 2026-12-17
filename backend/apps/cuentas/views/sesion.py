"""SesionViewSet: iniciar y cerrar sesión, quién soy y cambiar la clave (CU-01.1 y CU-01.3).

La vista solo valida el formato, llama al caso de uso y maneja la sesión HTTP (cookie). Las reglas
están en `apps/cuentas/services/`.
"""

from django.contrib.auth import login, logout, update_session_auth_hash
from django.middleware.csrf import get_token
from drf_spectacular.utils import OpenApiResponse, extend_schema, inline_serializer
from rest_framework import serializers, status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from apps.cuentas.serializers import (
    CambiarClaveSerializer,
    InicioSesionSerializer,
    SesionActualSerializer,
)
from apps.cuentas.services import (
    CambiarClave,
    CerrarSesion,
    DatosCambioClave,
    DatosInicioSesion,
    IniciarSesion,
)
from core.permisos import exigir_csrf
from core.utilidades.red import direccion_ip

MOTOR_DE_AUTENTICACION = "django.contrib.auth.backends.ModelBackend"


class SesionViewSet(viewsets.ViewSet):
    # Con una clave temporal solo se admiten estas acciones (CA3.4)
    acciones_con_clave_temporal = ("actual", "cerrar", "cambiar_clave")

    def get_permissions(self):
        if self.action in ("csrf", "iniciar"):
            return [AllowAny()]
        return super().get_permissions()

    @extend_schema(
        tags=["Sesión"],
        summary="Token CSRF",
        description=(
            "Entrega la cookie `csrftoken`. Debe pedirse antes de iniciar sesión y enviarse "
            "en `X-CSRFToken`. Todos los perfiles."
        ),
        responses=inline_serializer("TokenCsrf", {"token": serializers.CharField()}),
    )
    @action(detail=False, methods=["get"], url_path="csrf")
    def csrf(self, request):
        return Response({"token": get_token(request._request)})

    @extend_schema(
        tags=["Sesión"],
        summary="Iniciar sesión (CU-01.1)",
        description=(
            "Usuario y contraseña. Al quinto fallo seguido la cuenta se bloquea 30 minutos. "
            "Responde con la cookie de sesión httpOnly. Todos los perfiles."
        ),
        request=InicioSesionSerializer,
        responses={
            200: SesionActualSerializer,
            400: OpenApiResponse(
                description="Credenciales inválidas, cuenta bloqueada o desactivada"
            ),
        },
    )
    @action(detail=False, methods=["post"], url_path="iniciar")
    def iniciar(self, request):
        exigir_csrf(request)
        datos = InicioSesionSerializer(data=request.data)
        datos.is_valid(raise_exception=True)
        usuario = IniciarSesion(
            None,
            DatosInicioSesion(**datos.validated_data),
            direccion_ip=direccion_ip(request),
        ).ejecutar()
        login(request._request, usuario, backend=MOTOR_DE_AUTENTICACION)
        return Response(SesionActualSerializer(usuario).data)

    @extend_schema(tags=["Sesión"], summary="Cerrar sesión", request=None, responses={204: None})
    @action(detail=False, methods=["post"], url_path="cerrar")
    def cerrar(self, request):
        CerrarSesion(request.user, None, direccion_ip=direccion_ip(request)).ejecutar()
        logout(request._request)
        return Response(status=status.HTTP_204_NO_CONTENT)

    @extend_schema(
        tags=["Sesión"],
        summary="Usuario de la sesión",
        description=(
            "Quién es, su perfil y si debe cambiar la clave. Lo usan el menú y los guards "
            "del frontend. Todos los perfiles."
        ),
        responses=SesionActualSerializer,
    )
    @action(detail=False, methods=["get"], url_path="actual")
    def actual(self, request):
        return Response(SesionActualSerializer(request.user).data)

    @extend_schema(
        tags=["Sesión"],
        summary="Cambiar la contraseña (CU-01.3)",
        description=(
            "Obligatorio tras un restablecimiento. La clave nueva debe cumplir la política "
            "de longitud (RNF10). Todos los perfiles."
        ),
        request=CambiarClaveSerializer,
        responses={
            200: inline_serializer("ClaveCambiada", {"mensaje": serializers.CharField()}),
            400: OpenApiResponse(
                description="Clave actual incorrecta o clave nueva que no cumple la política"
            ),
        },
    )
    @action(detail=False, methods=["post"], url_path="cambiar-clave")
    def cambiar_clave(self, request):
        datos = CambiarClaveSerializer(data=request.data)
        datos.is_valid(raise_exception=True)
        usuario = CambiarClave(
            request.user,
            DatosCambioClave(**datos.validated_data),
            direccion_ip=direccion_ip(request),
        ).ejecutar()
        update_session_auth_hash(
            request._request, usuario
        )  # la sesión actual sigue abierta con la clave nueva
        return Response({"mensaje": "Su contraseña se actualizó."})
