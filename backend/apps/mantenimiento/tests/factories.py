from datetime import UTC, date, datetime

import factory

from apps.catalogos.models import TallerExterno, TipoEquipo
from apps.mantenimiento.models import Equipo, OrdenMantenimiento


class TallerFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = TallerExterno

    nombre = factory.Sequence(lambda n: f"Bobinados Huánuco {n}")


class EquipoFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Equipo

    tipo_equipo = factory.LazyFunction(lambda: TipoEquipo.objects.order_by("id").first())
    marca = "Hidrostal"
    codigo_interno = factory.Sequence(lambda n: f"BOM-{n:02d}")
    # `usuario_creacion` lo pone la prueba: mantenimiento no depende de cuentas (D08 §4.1).


class OrdenFactory(factory.django.DjangoModelFactory):
    """Una orden ya registrada, para las pruebas que solo la leen (reportes y búsqueda).
    `usuario_reporta` lo pone la prueba."""

    class Meta:
        model = OrdenMantenimiento

    codigo = factory.Sequence(lambda n: f"MAN-2026-{90000 + n:05d}")
    equipo = factory.SubFactory(
        EquipoFactory, usuario_creacion=factory.SelfAttribute("..usuario_reporta")
    )
    falla_observada = "No arranca"
    fecha_falla = date(2026, 12, 1)
    detiene_operacion = True
    fecha_reporte = datetime(2026, 12, 1, 12, 0, tzinfo=UTC)
