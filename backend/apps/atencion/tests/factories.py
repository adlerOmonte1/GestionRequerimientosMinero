import factory

from apps.atencion.models import AsignacionItem
from apps.pedidos.models import PedidoItem
from apps.pedidos.tests.factories import ColaboradorFactory, PedidoFactory, PedidoItemFactory

__all__ = [
    "AsignacionItemFactory",
    "ColaboradorFactory",
    "ItemEnAlmacenFactory",
    "PedidoFactory",
]


class ItemEnAlmacenFactory(PedidoItemFactory):
    """Listo para despachar. `despachos` la usa desde aquí porque no depende de `pedidos`
    (D08 §4.1)."""

    estado = PedidoItem.EN_ALMACEN


class AsignacionItemFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = AsignacionItem

    pedido_item = factory.SubFactory(PedidoItemFactory)
    usuario_asignado = factory.SubFactory(ColaboradorFactory)
    usuario_asigna = factory.SelfAttribute("usuario_asignado")
