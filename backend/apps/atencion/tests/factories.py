import factory

from apps.atencion.models import AsignacionItem
from apps.pedidos.tests.factories import ColaboradorFactory, PedidoItemFactory

__all__ = ["AsignacionItemFactory", "ColaboradorFactory"]


class AsignacionItemFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = AsignacionItem

    pedido_item = factory.SubFactory(PedidoItemFactory)
    usuario_asignado = factory.SubFactory(ColaboradorFactory)
    usuario_asigna = factory.SelfAttribute("usuario_asignado")
