"""Consultas de lectura de la auditoría (CU-09.4). No escribe: la única escritura es
`services/auditoria.py`."""

from django.db.models import Q, TextField
from django.db.models.functions import Cast

from apps.auditoria.models import EventoAuditoria


class EventoAuditoriaRepositorio:
    @staticmethod
    def todos():
        """Del más reciente al más antiguo, con su usuario."""
        return EventoAuditoria.objects.select_related("usuario").order_by("-fecha_hora", "-id")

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
