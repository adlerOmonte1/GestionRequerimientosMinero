"""UsuarioViewSet: administración de usuarios, solo para el Administrador.

Casos de uso CU-01.2 y CU-01.3 (RNF11).

Sin DELETE: un usuario solo se desactiva (RN19, CA2.4).
"""

from drf_spectacular.utils import extend_schema, extend_schema_view
from rest_framework import mixins, status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.cuentas.filters import UsuarioFilter
from apps.cuentas.models import Rol
from apps.cuentas.repositories import UsuarioRepositorio
from apps.cuentas.serializers import (
    CrearUsuarioSerializer,
    EditarUsuarioSerializer,
    UsuarioConClaveTemporalSerializer,
    UsuarioSerializer,
)
from apps.cuentas.services import (
    ActivarUsuario,
    CrearUsuario,
    DatosEdicionUsuario,
    DatosNuevoUsuario,
    DesactivarUsuario,
    EditarUsuario,
    RestablecerClavePorAdministrador,
)
from core.permisos import ClaveDefinitiva, PermisoPorPerfil
from core.utilidades.red import direccion_ip

SOLO_ADMINISTRADOR = "**Perfil:** solo el Administrador."


@extend_schema_view(
    list=extend_schema(
        tags=["Usuarios"],
        summary="Listar usuarios (W29)",
        description=(
            f"Paginado de 20. Filtros: `rol`, `is_active`, `q`. Nunca muestra contraseñas. "
            f"{SOLO_ADMINISTRADOR}"
        ),
    ),
)
class UsuarioViewSet(mixins.ListModelMixin, viewsets.GenericViewSet):
    serializer_class = UsuarioSerializer
    filterset_class = UsuarioFilter
    lookup_value_regex = r"\d+"
    permission_classes = [IsAuthenticated, ClaveDefinitiva, PermisoPorPerfil]
    perfiles_permitidos = {Rol.Nombre.ADMINISTRADOR}

    def get_queryset(self):
        return UsuarioRepositorio().listar()

    @extend_schema(
        tags=["Usuarios"],
        summary="Crear un usuario (CU-01.2, CA2.1)",
        description=(
            f"El sistema genera una contraseña temporal y la devuelve **una sola vez**; "
            f"el usuario debe cambiarla al ingresar. {SOLO_ADMINISTRADOR}"
        ),
        request=CrearUsuarioSerializer,
        responses={201: UsuarioConClaveTemporalSerializer},
    )
    def create(self, request):
        datos = CrearUsuarioSerializer(data=request.data)
        datos.is_valid(raise_exception=True)
        resultado = CrearUsuario(
            request.user,
            DatosNuevoUsuario(**datos.validated_data),
            direccion_ip=direccion_ip(request),
        ).ejecutar()
        cuerpo = {
            "usuario": UsuarioSerializer(resultado.usuario).data,
            "clave_temporal": resultado.clave_temporal,
        }
        return Response(cuerpo, status=status.HTTP_201_CREATED)

    @extend_schema(
        tags=["Usuarios"],
        summary="Editar un usuario (CU-01.2)",
        description=(
            f"Solo nombres, apellidos, cargo y perfil. No cambia el nombre de usuario "
            f"ni el estado. {SOLO_ADMINISTRADOR}"
        ),
        request=EditarUsuarioSerializer,
        responses=UsuarioSerializer,
    )
    def partial_update(self, request, pk=None):
        self.get_object()  # 404 si no existe
        datos = EditarUsuarioSerializer(data=request.data, partial=True)
        datos.is_valid(raise_exception=True)
        usuario = EditarUsuario(
            request.user,
            DatosEdicionUsuario(int(pk), dict(datos.validated_data)),
            direccion_ip=direccion_ip(request),
        ).ejecutar()
        return Response(UsuarioSerializer(usuario).data)

    @extend_schema(
        tags=["Usuarios"],
        summary="Desactivar un usuario (CU-01.2, CA2.3)",
        description=(
            f"Baja lógica: ya no puede ingresar y sus registros se conservan. El único "
            f"Administrador activo no se puede desactivar (CA2.5). {SOLO_ADMINISTRADOR}"
        ),
        request=None,
        responses=UsuarioSerializer,
    )
    @action(detail=True, methods=["post"])
    def desactivar(self, request, pk=None):
        self.get_object()
        usuario = DesactivarUsuario(
            request.user, int(pk), direccion_ip=direccion_ip(request)
        ).ejecutar()
        return Response(UsuarioSerializer(usuario).data)

    @extend_schema(
        tags=["Usuarios"],
        summary="Activar un usuario (CU-01.2)",
        description=SOLO_ADMINISTRADOR,
        request=None,
        responses=UsuarioSerializer,
    )
    @action(detail=True, methods=["post"])
    def activar(self, request, pk=None):
        self.get_object()
        usuario = ActivarUsuario(
            request.user, int(pk), direccion_ip=direccion_ip(request)
        ).ejecutar()
        return Response(UsuarioSerializer(usuario).data)

    @extend_schema(
        tags=["Usuarios"],
        summary="Restablecer la contraseña (CU-01.3, CA3.4)",
        description=(
            f"Genera una contraseña temporal y la devuelve **una sola vez**. "
            f"También desbloquea la cuenta. {SOLO_ADMINISTRADOR}"
        ),
        request=None,
        responses=UsuarioConClaveTemporalSerializer,
    )
    @action(detail=True, methods=["post"], url_path="restablecer-clave")
    def restablecer_clave(self, request, pk=None):
        self.get_object()
        resultado = RestablecerClavePorAdministrador(
            request.user, int(pk), direccion_ip=direccion_ip(request)
        ).ejecutar()
        cuerpo = {
            "usuario": UsuarioSerializer(resultado.usuario).data,
            "clave_temporal": resultado.clave_temporal,
        }
        return Response(cuerpo)
