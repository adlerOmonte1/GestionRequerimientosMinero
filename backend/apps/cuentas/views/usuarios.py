"""UsuarioViewSet: administración de usuarios, solo para el Administrador (CU-01.2 y CU-01.3,
RNF11).

Sin DELETE: un usuario solo se desactiva (RN19, CA2.4). Un usuario que no existe responde 404 porque
el
repositorio lanza DoesNotExist y ManejadorErrores lo traduce.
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
from apps.cuentas.services import usuarios as servicio_de_usuarios
from common.permisos import ClaveDefinitiva, PermisoPorPerfil
from common.red import direccion_ip
from common.serializadores import leer_cuerpo

SOLO_ADMINISTRADOR = "**Perfil:** solo el Administrador."


@extend_schema_view(
    list=extend_schema(
        tags=["Usuarios"],
        summary="Listar usuarios (W29)",
        description=(
            "Paginado de 20. Filtros: `rol`, `is_active`, `q`. Nunca muestra contraseñas. "
            f"{SOLO_ADMINISTRADOR}"
        ),
    ),
)
class UsuarioViewSet(mixins.ListModelMixin, viewsets.GenericViewSet):
    # 1. Atributos de clase
    serializer_class = UsuarioSerializer
    filterset_class = UsuarioFilter
    lookup_value_regex = r"\d+"
    permission_classes = [IsAuthenticated, ClaveDefinitiva, PermisoPorPerfil]
    perfiles_permitidos = {Rol.Nombre.ADMINISTRADOR}

    # 2. Consulta del listado
    def get_queryset(self):
        return UsuarioRepositorio.listar()

    # 3. Acciones, en el orden de la tabla de la API: crear, editar, desactivar, activar,
    # restablecer
    @extend_schema(
        tags=["Usuarios"],
        summary="Crear un usuario (CU-01.2, CA2.1)",
        description=(
            "El sistema genera una contraseña temporal y la devuelve **una sola vez**; "
            f"el usuario debe cambiarla al ingresar. {SOLO_ADMINISTRADOR}"
        ),
        request=CrearUsuarioSerializer,
        responses={201: UsuarioConClaveTemporalSerializer},
    )
    def create(self, request):
        usuario_nuevo = leer_cuerpo(CrearUsuarioSerializer, request)
        usuario, clave = servicio_de_usuarios.crear_usuario(
            usuario_nuevo, request.user, ip=direccion_ip(request)
        )
        respuesta = UsuarioConClaveTemporalSerializer({"usuario": usuario, "clave_temporal": clave})
        return Response(respuesta.data, status=status.HTTP_201_CREATED)

    @extend_schema(
        tags=["Usuarios"],
        summary="Editar un usuario (CU-01.2)",
        description=(
            "Solo nombres, apellidos, cargo y perfil. No cambia el nombre de usuario ni el estado. "
            f"{SOLO_ADMINISTRADOR}"
        ),
        request=EditarUsuarioSerializer,
        responses=UsuarioSerializer,
    )
    def partial_update(self, request, pk=None):
        cambios = leer_cuerpo(EditarUsuarioSerializer, request, partial=True)
        usuario = servicio_de_usuarios.editar_usuario(
            int(pk), cambios, request.user, ip=direccion_ip(request)
        )
        return Response(UsuarioSerializer(usuario).data)

    @extend_schema(
        tags=["Usuarios"],
        summary="Desactivar un usuario (CU-01.2, CA2.3)",
        description=(
            "Baja lógica: ya no puede ingresar y sus registros se conservan. "
            "El único Administrador activo no se puede desactivar (CA2.5). "
            f"{SOLO_ADMINISTRADOR}"
        ),
        request=None,
        responses=UsuarioSerializer,
    )
    @action(detail=True, methods=["post"])
    def desactivar(self, request, pk=None):
        usuario = servicio_de_usuarios.desactivar_usuario(
            int(pk), request.user, ip=direccion_ip(request)
        )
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
        usuario = servicio_de_usuarios.activar_usuario(
            int(pk), request.user, ip=direccion_ip(request)
        )
        return Response(UsuarioSerializer(usuario).data)

    @extend_schema(
        tags=["Usuarios"],
        summary="Restablecer la contraseña (CU-01.3, CA3.4)",
        description=(
            "Genera una contraseña temporal y la devuelve **una sola vez**. "
            f"También desbloquea la cuenta. {SOLO_ADMINISTRADOR}"
        ),
        request=None,
        responses=UsuarioConClaveTemporalSerializer,
    )
    @action(detail=True, methods=["post"], url_path="restablecer-clave")
    def restablecer_clave(self, request, pk=None):
        usuario, clave = servicio_de_usuarios.restablecer_clave(
            int(pk), request.user, ip=direccion_ip(request)
        )
        respuesta = UsuarioConClaveTemporalSerializer({"usuario": usuario, "clave_temporal": clave})
        return Response(respuesta.data)
