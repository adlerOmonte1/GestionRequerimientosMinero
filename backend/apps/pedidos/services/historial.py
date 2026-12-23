"""Historial de cambios de estado · HU09 · CU-09.2 · RF45: cada cambio queda en la misma
transacción."""

from apps.pedidos.models import HistorialEstadoItem, HistorialEstadoPedido


def registrar_cambio_de_item(
    item, estado_anterior, evento: str, autor, comentario=None, despacho_id=None
) -> None:
    """CU-09.2. Ejemplo: un ítem anulado → anterior 'REGISTRADO', nuevo 'ANULADO', evento 'anular',
    comentario con el motivo. Los cambios que causa un despacho guardan cuál fue (CU-06.2 CA2.2)."""
    HistorialEstadoItem.objects.create(
        pedido_item=item,
        estado_anterior=estado_anterior,
        estado_nuevo=item.estado,
        evento=evento,
        comentario=comentario,
        usuario=autor,
        despacho_id=despacho_id,
    )


def registrar_cambio_de_pedido(pedido, estado_anterior, autor, comentario=None) -> None:
    """CU-09.2."""
    HistorialEstadoPedido.objects.create(
        pedido=pedido,
        estado_anterior=estado_anterior,
        estado_nuevo=pedido.estado,
        comentario=comentario,
        usuario=autor,
    )
