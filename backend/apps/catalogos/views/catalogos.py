"""Controladores REST de los catálogos base (CU-01.4, CU-01.5 CA5.3, CU-07.5).

Un `ViewSet` por catálogo, todos con la misma forma: listar (vigentes por defecto), agregar,
editar, desactivar y activar. Sin `DELETE`: la baja es siempre lógica (RN19, CA4.4). La lógica de
negocio vive en `services/catalogos.py`; aquí solo se traduce HTTP.
"""

from drf_spectacular.utils import extend_schema, extend_schema_view
from rest_framework import mixins, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.catalogos.filters import CatalogoFilter
from apps.catalogos.permissions import permisos_de
from apps.catalogos.repositories import (
    CategoriaItemRepositorio,
    FrenteAreaRepositorio,
    ItemCatalogoRepositorio,
    MotivoNoEnvioRepositorio,
    TallerExternoRepositorio,
    TipoEquipoRepositorio,
    TipoVehiculoRepositorio,
    UnidadMedidaRepositorio,
)
from apps.catalogos.serializers import (
    CategoriaItemCreateSerializer,
    CategoriaItemSerializer,
    FrenteAreaCreateSerializer,
    FrenteAreaSerializer,
    ItemCatalogoCreateSerializer,
    ItemCatalogoSerializer,
    MotivoNoEnvioCreateSerializer,
    MotivoNoEnvioSerializer,
    TallerExternoCreateSerializer,
    TallerExternoSerializer,
    TipoEquipoCreateSerializer,
    TipoEquipoSerializer,
    TipoVehiculoCreateSerializer,
    TipoVehiculoSerializer,
    UnidadMedidaCreateSerializer,
    UnidadMedidaSerializer,
)
from apps.catalogos.services import catalogos
from common.permisos import PuedeRegistrarTalleres

_VERDADERO = {"1", "true", "True", "si", "sí"}


@extend_schema_view(
    list=extend_schema(
        summary="Listar el catálogo (CU-01.4, CA4.1)",
        description=(
            "Paginado de 20. Solo los vigentes; `?incluir_inactivos=true` muestra también los "
            "desactivados. `?buscar=` ignora mayúsculas y tildes. **Perfil:** todos."
        ),
    ),
    create=extend_schema(
        summary="Agregar un valor (CU-01.4, CA4.2 y CA4.3)",
        description="Un nombre repetido, aunque cambien mayúsculas o tildes, responde 400.",
    ),
    partial_update=extend_schema(summary="Editar un valor (CU-01.4)"),
    desactivar=extend_schema(summary="Desactivar un valor (CU-01.4 CA4.4; CU-01.5 CA5.3)"),
    activar=extend_schema(summary="Activar un valor (CU-01.4)"),
)
class CatalogoViewSet(mixins.ListModelMixin, viewsets.GenericViewSet):
    """Compuesto por mixins explícitos, sin `DestroyModelMixin`: la clase no ofrece la capacidad de
    borrar, en vez de ofrecerla y bloquearla después. Cada catálogo la hereda y solo dice su
    repositorio y sus serializers."""

    http_method_names = ["get", "post", "patch", "head", "options"]
    filterset_class = CatalogoFilter
    lookup_value_regex = r"\d+"

    repositorio = None
    serializer_salida = None
    serializer_alta = None
    permiso_para_agregar = None  # por defecto, el de gestionar catálogos (Administrador)

    def get_permissions(self):
        if self.permiso_para_agregar is None:
            return permisos_de(self.action)
        return permisos_de(self.action, permiso_para_agregar=self.permiso_para_agregar)

    def get_queryset(self):
        if self.action != "list":
            # Las acciones de detalle alcanzan también a los desactivados: sin ello no se
            # podría reactivar.
            return self.repositorio.todos()
        incluir_inactivos = self.request.query_params.get("incluir_inactivos") in _VERDADERO
        return self.repositorio.todos() if incluir_inactivos else self.repositorio.vigentes()

    def get_serializer_class(self):
        if self.action in ("create", "partial_update"):
            return self.serializer_alta
        return self.serializer_salida

    def create(self, request, *args, **kwargs):
        entrada = self.get_serializer(data=request.data)
        entrada.is_valid(raise_exception=True)
        registro = catalogos.crear_valor(self.repositorio, entrada.validated_data, request.user)
        return Response(self.serializer_salida(registro).data, status=status.HTTP_201_CREATED)

    def partial_update(self, request, *args, **kwargs):
        registro = self.get_object()
        entrada = self.get_serializer(data=request.data, partial=True)
        entrada.is_valid(raise_exception=True)
        registro = catalogos.actualizar_valor(
            self.repositorio, registro, entrada.validated_data, request.user
        )
        return Response(self.serializer_salida(registro).data)

    @action(detail=True, methods=["post"])
    def desactivar(self, request, pk=None):
        registro = catalogos.desactivar_valor(self.get_object(), request.user)
        return Response(self.serializer_salida(registro).data)

    @action(detail=True, methods=["post"])
    def activar(self, request, pk=None):
        registro = catalogos.activar_valor(self.get_object(), request.user)
        return Response(self.serializer_salida(registro).data)


@extend_schema(tags=["Catálogos · Unidades de medida"])
class UnidadMedidaViewSet(CatalogoViewSet):
    repositorio = UnidadMedidaRepositorio
    serializer_salida = UnidadMedidaSerializer
    serializer_alta = UnidadMedidaCreateSerializer


@extend_schema(tags=["Catálogos · Categorías de ítem"])
class CategoriaItemViewSet(CatalogoViewSet):
    repositorio = CategoriaItemRepositorio
    serializer_salida = CategoriaItemSerializer
    serializer_alta = CategoriaItemCreateSerializer


@extend_schema(tags=["Catálogos · Ítems"])
class ItemCatalogoViewSet(CatalogoViewSet):
    """`?buscar=` da las sugerencias al escribir un pedido; los ítems desactivados no aparecen
    (CU-01.5 CA5.3)."""

    repositorio = ItemCatalogoRepositorio
    serializer_salida = ItemCatalogoSerializer
    serializer_alta = ItemCatalogoCreateSerializer


@extend_schema(tags=["Catálogos · Motivos de no envío"])
class MotivoNoEnvioViewSet(CatalogoViewSet):
    repositorio = MotivoNoEnvioRepositorio
    serializer_salida = MotivoNoEnvioSerializer
    serializer_alta = MotivoNoEnvioCreateSerializer


@extend_schema(tags=["Catálogos · Frentes o áreas"])
class FrenteAreaViewSet(CatalogoViewSet):
    repositorio = FrenteAreaRepositorio
    serializer_salida = FrenteAreaSerializer
    serializer_alta = FrenteAreaCreateSerializer


@extend_schema(tags=["Catálogos · Tipos de equipo"])
class TipoEquipoViewSet(CatalogoViewSet):
    repositorio = TipoEquipoRepositorio
    serializer_salida = TipoEquipoSerializer
    serializer_alta = TipoEquipoCreateSerializer


@extend_schema(tags=["Catálogos · Tipos de vehículo"])
class TipoVehiculoViewSet(CatalogoViewSet):
    repositorio = TipoVehiculoRepositorio
    serializer_salida = TipoVehiculoSerializer
    serializer_alta = TipoVehiculoCreateSerializer


@extend_schema(tags=["Catálogos · Talleres"])
class TallerExternoViewSet(CatalogoViewSet):
    """CU-07.5: la Oficina también agrega talleres (CA5.1); editarlos y desactivarlos sigue siendo
    del Administrador. Un nombre repetido se advierte antes de guardar (CA5.3)."""

    repositorio = TallerExternoRepositorio
    serializer_salida = TallerExternoSerializer
    serializer_alta = TallerExternoCreateSerializer
    permiso_para_agregar = PuedeRegistrarTalleres
