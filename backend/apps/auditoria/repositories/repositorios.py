"""Consultas de lectura de la auditoría (CU-09.4). No escribe: la única escritura es
`services/auditoria.py`."""

from django.contrib.auth import get_user_model
from django.db.models import Case, OuterRef, Q, Subquery, TextField, When
from django.db.models.functions import Cast

from apps.auditoria.models import EventoAuditoria


class EventoAuditoriaRepositorio:
    @staticmethod
    def todos():
        """Del más reciente al más antiguo, con su usuario y, si el registro afectado es un
        usuario, su nombre de usuario en `username_afectado` (en la misma consulta)."""
        usuario_afectado = get_user_model().objects.filter(pk=OuterRef("entidad_id"))
        return (
            EventoAuditoria.objects.select_related("usuario")
            .annotate(
                username_afectado=Case(
                    When(entidad="usuario", then=Subquery(usuario_afectado.values("username")[:1]))
                )
            )
            .order_by("-fecha_hora", "-id")
        )

    @staticmethod
    def buscar(consulta, texto: str):
        """Los eventos cuyo código, usuario, motivo o valores contienen el texto."""
        return consulta.annotate(
            anteriores_como_texto=Cast("valores_anteriores", TextField()),
            nuevos_como_texto=Cast("valores_nuevos", TextField()),
        ).filter(
            Q(codigo_entidad__icontains=texto)
            | Q(usuario__username__icontains=texto)
            | Q(usuario__nombres__icontains=texto)
            | Q(usuario__apellidos__icontains=texto)
            | Q(motivo__icontains=texto)
            | Q(anteriores_como_texto__icontains=texto)
            | Q(nuevos_como_texto__icontains=texto)
        )
