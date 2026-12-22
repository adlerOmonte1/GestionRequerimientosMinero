"""Administración de usuarios, solo para el Administrador (CU-01.2 y CU-01.3, RNF11).

Sin DELETE: un usuario solo se desactiva (RN19, CA2.4). Un usuario que no existe responde 404.
"""

from django.shortcuts import get_object_or_404
from drf_spectacular.utils import extend_schema
from rest_framework import generics, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.cuentas.filters import UsuarioFilter
from apps.cuentas.models import Usuario
from apps.cuentas.repositories import UsuarioRepositorio
from apps.cuentas.serializers import (
    UsuarioConClaveTemporalSerializer,
    UsuarioCreateSerializer,
    UsuarioOpcionSerializer,
    UsuarioSerializer,
    UsuarioUpdateSerializer,
)
from apps.cuentas.services import usuarios as servicio
from common.permisos import ClaveDefinitiva, PuedeAtenderPedidos, PuedeGestionarUsuarios
from common.red import ip_del_cliente

SOLO_ADMINISTRADOR = "**Perfil:** solo el Administrador."


class UsuarioListCreateView(generics.ListCreateAPIView):
    """`GET/POST /api/v1/usuarios/` — W29. Filtros `rol`, `is_active` y `q`."""

    permission_classes = [IsAuthenticated, ClaveDefinitiva, PuedeGestionarUsuarios]
    serializer_class = UsuarioSerializer
    filterset_class = UsuarioFilter

    def get_queryset(self):
        return UsuarioRepositorio.listar_todos()

    @extend_schema(
        tags=["Usuarios"],
        summary="Listar usuarios (W29)",
        description=f"Paginado de 20. Nunca muestra contraseñas. {SOLO_ADMINISTRADOR}",
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)

    @extend_schema(
        tags=["Usuarios"],
        summary="Crear un usuario (CU-01.2, CA2.1)",
        description=(
            "El sistema genera una contraseña temporal y la devuelve **una sola vez**; "
            f"el usuario debe cambiarla al ingresar. {SOLO_ADMINISTRADOR}"
        ),
        request=UsuarioCreateSerializer,
        responses={201: UsuarioConClaveTemporalSerializer},
    )
    def post(self, request, *args, **kwargs):
        entrada = UsuarioCreateSerializer(data=request.data)
        entrada.is_valid(raise_exception=True)
        usuario, clave = servicio.crear_usuario(
            entrada.validated_data, request.user, ip=ip_del_cliente(request)
        )
        respuesta = UsuarioConClaveTemporalSerializer({"usuario": usuario, "clave_temporal": clave})
        return Response(respuesta.data, status=status.HTTP_201_CREATED)


class UsuarioOpcionesView(generics.ListAPIView):
    """`GET /api/v1/usuarios/opciones/` — usuarios activos para elegir en W10 y W14. Filtro
    `rol`. Sin paginar: es una lista de selección."""

    permission_classes = [IsAuthenticated, ClaveDefinitiva, PuedeAtenderPedidos]
    serializer_class = UsuarioOpcionSerializer
    filterset_class = UsuarioFilter
    pagination_class = None

    def get_queryset(self):
        return UsuarioRepositorio.listar_activos()

    @extend_schema(tags=["Usuarios"], summary="Personas que se pueden elegir (W10 y W14)")
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)


class UsuarioDetailView(generics.GenericAPIView):
    """`PATCH /api/v1/usuarios/{id}/` — CU-01.2. Sin GET, PUT ni DELETE (tabla de rutas del D08)."""

    permission_classes = [IsAuthenticated, ClaveDefinitiva, PuedeGestionarUsuarios]
    serializer_class = UsuarioSerializer

    def get_queryset(self):
        return UsuarioRepositorio.listar_todos()

    @extend_schema(
        tags=["Usuarios"],
        summary="Editar un usuario (CU-01.2)",
        description=(
            "Solo nombres, apellidos, cargo y perfil. No cambia el nombre de usuario ni el estado. "
            f"{SOLO_ADMINISTRADOR}"
        ),
        request=UsuarioUpdateSerializer,
        responses=UsuarioSerializer,
    )
    def patch(self, request, pk):
        entrada = UsuarioUpdateSerializer(data=request.data, partial=True)
        entrada.is_valid(raise_exception=True)
        usuario = servicio.actualizar_usuario(
            self.get_object(), entrada.validated_data, request.user, ip=ip_del_cliente(request)
        )
        return Response(UsuarioSerializer(usuario).data)


class _AccionSobreUsuario(generics.GenericAPIView):
    permission_classes = [IsAuthenticated, ClaveDefinitiva, PuedeGestionarUsuarios]
    serializer_class = UsuarioSerializer

    def _usuario(self, pk):
        return get_object_or_404(Usuario.objects.select_related("rol"), pk=pk)


class UsuarioDesactivarView(_AccionSobreUsuario):
    """`POST /api/v1/usuarios/{id}/desactivar/` — CU-01.2 CA2.3 y CA2.5."""

    @extend_schema(
        tags=["Usuarios"],
        summary="Desactivar un usuario (CU-01.2, CA2.3)",
        description=(
            "Baja lógica: ya no puede ingresar y sus registros se conservan. "
            f"El único Administrador activo no se puede desactivar (CA2.5). {SOLO_ADMINISTRADOR}"
        ),
        request=None,
        responses=UsuarioSerializer,
    )
    def post(self, request, pk):
        usuario = servicio.desactivar_usuario(
            self._usuario(pk), request.user, ip=ip_del_cliente(request)
        )
        return Response(UsuarioSerializer(usuario).data)


class UsuarioActivarView(_AccionSobreUsuario):
    """`POST /api/v1/usuarios/{id}/activar/` — CU-01.2 CA2.3."""

    @extend_schema(
        tags=["Usuarios"],
        summary="Activar un usuario (CU-01.2)",
        description=SOLO_ADMINISTRADOR,
        request=None,
        responses=UsuarioSerializer,
    )
    def post(self, request, pk):
        usuario = servicio.activar_usuario(
            self._usuario(pk), request.user, ip=ip_del_cliente(request)
        )
        return Response(UsuarioSerializer(usuario).data)


class UsuarioRestablecerClaveView(_AccionSobreUsuario):
    """`POST /api/v1/usuarios/{id}/restablecer-clave/` — CU-01.3 CA3.4. La contraseña temporal
    viaja solo en esta respuesta."""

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
    def post(self, request, pk):
        usuario = self._usuario(pk)
        clave = servicio.restablecer_clave(usuario, request.user, ip=ip_del_cliente(request))
        respuesta = UsuarioConClaveTemporalSerializer({"usuario": usuario, "clave_temporal": clave})
        return Response(respuesta.data)
