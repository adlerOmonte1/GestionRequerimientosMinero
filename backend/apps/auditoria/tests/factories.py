from datetime import UTC, datetime

import factory

from apps.auditoria.models import EventoAuditoria


class EventoAuditoriaFactory(factory.django.DjangoModelFactory):
    """Un evento ya guardado, para las pruebas de consulta. `fecha_hora` se puede fijar aquí; en
    producción la pone la base."""

    class Meta:
        model = EventoAuditoria

    accion = "CREAR"
    entidad = "usuario"
    entidad_id = factory.Sequence(lambda n: n + 1)
    fecha_hora = datetime(2026, 12, 18, 15, 0, tzinfo=UTC)
