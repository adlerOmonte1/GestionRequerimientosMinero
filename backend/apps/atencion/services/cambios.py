"""Lo que todo cambio de atención hace igual · HU04: bloquear el ítem con la versión que se vio
(RN22), aplicar la transición del D03 §8.1, guardar, dejar la línea de tiempo y recalcular el
pedido (CA8.2). Se usa dentro de la transacción del caso de uso."""

from apps.pedidos.repositories import ItemRepositorio, PedidoRepositorio
from apps.pedidos.services.estado_pedido import recalcular_estado_del_pedido
from apps.pedidos.services.estados import siguiente_estado_del_item
from apps.pedidos.services.historial import registrar_cambio_de_item
from apps.pedidos.services.validadores import exigir_version


def bloquear_item(item, version_vista: int):
    """HU04 CA1.8: primero el pedido y después el ítem, siempre en ese orden, para no cruzar
    bloqueos."""
    pedido = PedidoRepositorio.bloquear(item.pedido_id)
    item = ItemRepositorio.bloquear(item.pk)
    exigir_version(item, version_vista)
    item.pedido = pedido
    return item


def aplicar_transicion(item, evento: str, autor, comentario: str | None = None) -> None:
    """HU04 CA1.9 y CA8.6: cambia el estado (409 si el D03 no lo permite) y lo anota en la línea
    de tiempo."""
    estado_anterior = item.estado
    item.estado = siguiente_estado_del_item(item.estado, evento)
    registrar_cambio_de_item(item, estado_anterior, evento, autor, comentario)


def guardar_item(item, autor, momento) -> None:
    """HU04 CA8.2: sube la versión y recalcula el estado del pedido."""
    item.version += 1
    item.save()
    recalcular_estado_del_pedido(item.pedido, autor, momento)


def limpiar_datos_de_la_decision(item) -> None:
    """HU04 CA1.7 (RN25): al volver a REGISTRADO o decidir de nuevo, lo anterior queda solo en el
    historial."""
    item.descripcion_reemplazo = None
    item.motivo_no_envio = None
    item.comentario_no_envio = None
    item.motivo_postergacion = None
    item.fecha_prevista = None
    item.fecha_hora_compra = None
    item.proveedor = None
