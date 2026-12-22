import uuid
from datetime import UTC, date, datetime
from decimal import Decimal

import factory

from apps.catalogos.models import UnidadMedida
from apps.cuentas.models import Rol
from apps.cuentas.tests.factories import RolFactory, UsuarioFactory
from apps.pedidos.models import ConsultaItem, Pedido, PedidoItem


class SolicitanteFactory(UsuarioFactory):
    """Un usuario de la unidad minera."""

    username = factory.Sequence(lambda n: f"mina.solicitante{n}")
    rol = factory.LazyFunction(lambda: RolFactory(nombre=Rol.UNIDAD_MINERA))


class ColaboradorFactory(UsuarioFactory):
    """Un usuario de la oficina. Vive aquí porque `atencion` no depende de `cuentas` (D08 §4.1)."""

    username = factory.Sequence(lambda n: f"oficina.colaborador{n}")
    rol = factory.LazyFunction(lambda: RolFactory(nombre=Rol.OFICINA))


class PedidoFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Pedido

    codigo = factory.Sequence(lambda n: f"PED-2026-{90000 + n:05d}")
    uuid_cliente = factory.LazyFunction(uuid.uuid4)
    tipo = Pedido.REGULAR
    fecha_necesaria = date(2026, 12, 19)
    fecha_hora_dispositivo = datetime(2026, 12, 18, 15, 0, tzinfo=UTC)
    usuario_solicitante = factory.SubFactory(SolicitanteFactory)
    usuario_registro = factory.SelfAttribute("usuario_solicitante")


class PedidoItemFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = PedidoItem

    pedido = factory.SubFactory(PedidoFactory)
    descripcion = factory.Sequence(lambda n: f"Manguera {n}")
    cantidad = Decimal("2")
    unidad_medida = factory.LazyFunction(lambda: UnidadMedida.objects.order_by("id").first())
    usuario_registro = factory.SelfAttribute("pedido.usuario_solicitante")


class ConsultaItemFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = ConsultaItem

    pedido_item = factory.SubFactory(PedidoItemFactory, estado=PedidoItem.EN_CONSULTA)
    pregunta = "¿Sirve de 14 pulgadas?"
    usuario_pregunta = factory.SubFactory(UsuarioFactory, username="oficina.pregunta")
