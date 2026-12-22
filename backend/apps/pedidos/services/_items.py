"""Alta de un ítem, común al registro del pedido y a «agregar ítem» · HU02 · CU-02.1 y CU-02.5."""

from apps.catalogos.services.items import incorporar_item
from apps.pedidos.models import PedidoItem
from common.eventos import PublicadorEventos

from .historial import registrar_cambio_de_item


def crear_item(
    pedido, item_limpio: dict, autor, publicador: PublicadorEventos, evento: str = "registrar"
) -> PedidoItem:
    """CA1.1 y CU-01.5 CA5.1: el ítem queda REGISTRADO y su descripción en el catálogo. `evento`
    es «registrar» al enviar el pedido y «agregar» cuando se suma después (CA5.3)."""
    item_de_catalogo, _ = incorporar_item(
        item_limpio["descripcion"],
        autor,
        unidad_medida=item_limpio["unidad_medida"],
        categoria_item=item_limpio["categoria_item"],
        publicador=publicador,
    )
    item = PedidoItem.objects.create(
        pedido=pedido, item_catalogo=item_de_catalogo, usuario_registro=autor, **item_limpio
    )
    registrar_cambio_de_item(item, None, evento, autor)
    return item
