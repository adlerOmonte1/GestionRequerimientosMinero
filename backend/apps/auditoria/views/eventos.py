"""Controlador REST de la auditoría, solo lectura y solo para el Administrador (CU-09.4, RF47).

No existe ruta para crear, modificar ni borrar un registro (CA1.2, RNF12): la clase no trae esos
mixins, así que la API responde 405.
"""

from drf_spectacular.utils import extend_schema, extend_schema_view
from rest_framework import mixins, viewsets
from rest_framework.permissions import IsAuthenticated

from apps.auditoria.filters import EventoAuditoriaFilter
from apps.auditoria.repositories import EventoAuditoriaRepositorio
from apps.auditoria.serializers import EventoAuditoriaSerializer
from common.permisos import ClaveDefinitiva, PuedeConsultarAuditoria


@extend_schema_view(
    list=extend_schema(
        summary="Consultar la auditoría (CU-09.4, CA4.1)",
        description=(
            "Paginado de 20, del más reciente al más antiguo. Filtros: `usuario`, `accion`, "
            "`entidad`, `desde` y `hasta` (hora de Lima) y `buscar`. **Perfil:** Administrador."
        ),
    ),
    retrieve=extend_schema(summary="Ver un registro con sus valores (CU-09.4, CA4.2)"),
)
@extend_schema(tags=["Auditoría"])
class EventoAuditoriaViewSet(
    mixins.ListModelMixin, mixins.RetrieveModelMixin, viewsets.GenericViewSet
):
    http_method_names = ["get", "head", "options"]
    permission_classes = [IsAuthenticated, ClaveDefinitiva, PuedeConsultarAuditoria]
    serializer_class = EventoAuditoriaSerializer
    filterset_class = EventoAuditoriaFilter
    lookup_value_regex = r"\d+"

    def get_queryset(self):
        return EventoAuditoriaRepositorio.todos()
