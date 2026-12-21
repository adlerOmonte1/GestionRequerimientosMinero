"""Sesión: token CSRF, iniciar y cerrar sesión, quién soy y cambiar la clave (CU-01.1, CU-01.3).

Cada vista lee el cuerpo con su serializer, llama al servicio y responde: las reglas están en
`apps/cuentas/services/`. Lo único propio de HTTP que hacen es abrir y cerrar la cookie de sesión.
"""

from django.contrib.auth import login, logout, update_session_auth_hash
from django.middleware.csrf import get_token
from drf_spectacular.utils import OpenApiResponse, extend_schema, inline_serializer
from rest_framework import serializers, status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.cuentas.serializers import (
    CambiarClaveSerializer,
    InicioSesionSerializer,
    SesionActualSerializer,
)
from apps.cuentas.services import autenticacion as servicio_de_autenticacion
from apps.cuentas.services import usuarios as servicio_de_usuarios
from common.permisos import ClaveDefinitiva, CsrfObligatorio
from common.red import ip_del_cliente

MOTOR_DE_AUTENTICACION = "django.contrib.auth.backends.ModelBackend"


class TokenCsrfView(APIView):
    """`GET /api/v1/sesion/csrf/` — entrega la cookie `csrftoken` antes de iniciar sesión."""

    permission_classes = [AllowAny]

    @extend_schema(
        tags=["Sesión"],
        summary="Token CSRF",
        description=(
            "Entrega la cookie `csrftoken`. Debe pedirse antes de iniciar sesión y enviarse "
            "en `X-CSRFToken`. Todos los perfiles."
        ),
        responses=inline_serializer("TokenCsrf", {"token": serializers.CharField()}),
    )
    def get(self, request):
        return Response({"token": get_token(request._request)})


class IniciarSesionView(APIView):
    """`POST /api/v1/sesion/iniciar/` — CU-01.1. Pública, pero exige el token CSRF."""

    permission_classes = [AllowAny, CsrfObligatorio]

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
    def post(self, request):
        entrada = InicioSesionSerializer(data=request.data)
        entrada.is_valid(raise_exception=True)
        usuario = servicio_de_autenticacion.iniciar_sesion(
            entrada.validated_data["username"],
            entrada.validated_data["clave"],
            ip=ip_del_cliente(request),
        )
        login(request._request, usuario, backend=MOTOR_DE_AUTENTICACION)  # abre la cookie
        return Response(SesionActualSerializer(usuario).data)


class CerrarSesionView(APIView):
    """`POST /api/v1/sesion/cerrar/` — el D08 no audita el cierre de sesión."""

    permission_classes = [IsAuthenticated, ClaveDefinitiva]
    permite_clave_temporal = True

    @extend_schema(tags=["Sesión"], summary="Cerrar sesión", request=None, responses={204: None})
    def post(self, request):
        logout(request._request)
        return Response(status=status.HTTP_204_NO_CONTENT)


class SesionActualView(APIView):
    """`GET /api/v1/sesion/actual/` — lo que usan el menú y los guards del frontend."""

    permission_classes = [IsAuthenticated, ClaveDefinitiva]
    permite_clave_temporal = True

    @extend_schema(
        tags=["Sesión"],
        summary="Usuario de la sesión",
        description=(
            "Quién es, su perfil y si debe cambiar la clave. Lo usan el menú y los guards "
            "del frontend. Todos los perfiles."
        ),
        responses=SesionActualSerializer,
    )
    def get(self, request):
        return Response(SesionActualSerializer(request.user).data)


class CambiarClaveView(APIView):
    """`POST /api/v1/sesion/cambiar-clave/` — CU-01.3 CA3.4. Solo la propia contraseña."""

    permission_classes = [IsAuthenticated, ClaveDefinitiva]
    permite_clave_temporal = True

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
    def post(self, request):
        entrada = CambiarClaveSerializer(data=request.data)
        entrada.is_valid(raise_exception=True)
        usuario = servicio_de_usuarios.cambiar_clave_propia(
            request.user,
            entrada.validated_data["clave_actual"],
            entrada.validated_data["clave_nueva"],
            ip=ip_del_cliente(request),
        )
        # Cambiar la clave invalida las sesiones; esta se renueva para no sacar al usuario.
        update_session_auth_hash(request._request, usuario)
        return Response({"mensaje": servicio_de_usuarios.MENSAJE_CLAVE_CAMBIADA})
