"""Despachos ya registrados, para las pruebas que solo los leen (reportes y búsqueda)."""

from datetime import UTC, datetime
from decimal import Decimal

import factory

from apps.catalogos.tests.factories import VehiculoFactory
from apps.despachos.models import Despacho, DespachoDetalle


class DespachoFactory(factory.django.DjangoModelFactory):
    """`usuario_registro` lo pone la prueba: despachos no depende de cuentas (D08 §4.1)."""

    class Meta:
        model = Despacho

    codigo = factory.Sequence(lambda n: f"DES-2026-{90000 + n:05d}")
    sentido = Despacho.HACIA_MINA
    vehiculo = factory.SubFactory(VehiculoFactory)
    chofer = factory.SelfAttribute("vehiculo.chofer_habitual")
    fecha_hora_salida = datetime(2026, 12, 11, 13, 0, tzinfo=UTC)


class DespachoDetalleFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = DespachoDetalle

    despacho = factory.SubFactory(DespachoFactory)
    cantidad_enviada = Decimal("2")


def crear_linea_recibida(despacho, item, estado_recepcion: str, usuario, momento):
    """Una línea que ya pasó por la recepción: el D07 exige quién la recibió y cuándo."""
    return DespachoDetalleFactory(
        despacho=despacho,
        pedido_item=item,
        estado_recepcion=estado_recepcion,
        usuario_recepcion=usuario,
        fecha_recepcion=momento,
    )
