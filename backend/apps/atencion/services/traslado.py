"""Lo que un despacho le hace a un ítem · HU05 CA2.3, CA2.4 y CA5.1 · HU06 CA1.3 y CA3.1.

Está en `atencion` porque `despachos` no puede importar `pedidos` (D08 §4.1). Cada función
bloquea el ítem, aplica la transición del D03 §8.1, deja la línea de tiempo con el despacho y
recalcula el pedido. Se llaman dentro de la transacción del despacho; los avisos y la auditoría
los publica `despachos`.
"""

from decimal import Decimal

from apps.atencion.repositories import AsignacionRepositorio
from apps.pedidos.models import PedidoItem
from apps.pedidos.repositories import ItemRepositorio, PedidoRepositorio
from apps.pedidos.services.divisor import crear_reposicion, dividir_item
from apps.pedidos.services.estado_pedido import recalcular_estado_del_pedido
from apps.pedidos.services.estados import siguiente_estado_del_item
from apps.pedidos.services.historial import registrar_cambio_de_item
from common.excepciones import TransicionNoPermitida, ValidacionNegocio

from .responsables import dejar_como_responsables

MENSAJE_ITEM_INEXISTENTE = "Uno de los ítems elegidos ya no existe: recargue la pantalla."
MENSAJE_CANTIDAD_ENVIADA = "La cantidad que se envía debe ser mayor que 0 y no pasar de {maximo}."
MENSAJE_SIN_OBSERVACION = "Solo se repone lo que llegó dañado o diferente."
MENSAJE_YA_REPUESTO = "Ese ítem ya tiene una reposición pedida."


def bloquear_items(items_ids: list[int]) -> list[PedidoItem]:
    """HU05 CA2.1: primero los pedidos, en orden, y después los ítems: así no se cruzan bloqueos."""
    pedidos_ids = ItemRepositorio.todos().filter(pk__in=items_ids)
    pedidos = {}
    for pedido_id in sorted(set(pedidos_ids.values_list("pedido_id", flat=True))):
        pedidos[pedido_id] = PedidoRepositorio.bloquear(pedido_id)
    items = []
    for item_id in items_ids:
        items.append(_bloquear_item(item_id, pedidos))
    return items


def _bloquear_item(item_id: int, pedidos: dict) -> PedidoItem:
    try:
        item = ItemRepositorio.bloquear(item_id)
    except PedidoItem.DoesNotExist as error:
        raise ValidacionNegocio(MENSAJE_ITEM_INEXISTENTE, campo="items") from error
    # El mismo objeto pedido para todos sus ítems: así su estado se recalcula sobre lo último.
    item.pedido = pedidos[item.pedido_id]
    return item


def _cambiar_estado(item, evento: str, autor, despacho_id: int, comentario=None) -> None:
    estado_anterior = item.estado
    item.estado = siguiente_estado_del_item(item.estado, evento)
    item.version += 1
    item.save()
    registrar_cambio_de_item(
        item, estado_anterior, evento, autor, comentario, despacho_id=despacho_id
    )


def despachar_item(
    item: PedidoItem, cantidad: Decimal, autor, *, despacho_id: int, comentario: str, momento
) -> None:
    """HU05 CA2.3 y CA2.4 (RN23). De 10, se envían 6: esa línea pasa a DESPACHADO y nace otra de
    4 que sigue EN_ALMACEN, con los mismos responsables."""
    if cantidad <= 0 or cantidad > item.cantidad:
        maximo = f"{item.cantidad.normalize():f}"
        raise ValidacionNegocio(MENSAJE_CANTIDAD_ENVIADA.format(maximo=maximo), campo="items")
    if cantidad < item.cantidad:
        saldo = dividir_item(item, cantidad, "DIVISION_DESPACHO", autor, momento)
        _copiar_responsables(item, saldo, autor, momento)
    _cambiar_estado(item, "despachar", autor, despacho_id, comentario)
    recalcular_estado_del_pedido(item.pedido, autor, momento)


def _copiar_responsables(original, saldo, autor, momento) -> None:
    vigentes = AsignacionRepositorio.vigentes_del_item(original)
    dejar_como_responsables(saldo, [fila.usuario_asignado for fila in vigentes], autor, momento)


def recibir_item(
    item: PedidoItem,
    recibida: Decimal,
    con_observacion: bool,
    autor,
    *,
    despacho_id: int,
    comentario: str | None,
    momento,
) -> None:
    """HU06 CA1.1 y CA1.3 (RN24). De 10 enviados llegan 7: esa línea queda recibida y nace otra
    de 3 en FALTANTE. Si no llegó nada, toda la línea queda FALTANTE."""
    llegado = "observar" if con_observacion else "recibir"
    if recibida == 0:
        _cambiar_estado(item, "faltar", autor, despacho_id, comentario)
    elif recibida < item.cantidad:
        saldo = dividir_item(item, recibida, "DIVISION_RECEPCION", autor, momento)
        _cambiar_estado(saldo, "faltar", autor, despacho_id, comentario)
        _cambiar_estado(item, llegado, autor, despacho_id, comentario)
    else:
        _cambiar_estado(item, llegado, autor, despacho_id, comentario)
    recalcular_estado_del_pedido(item.pedido, autor, momento)


def devolver_item_al_almacen(
    item: PedidoItem, autor, *, despacho_id: int, comentario: str, momento
) -> None:
    """HU05 CA5.1 y CA5.4: el despacho se anuló, el ítem vuelve a EN_ALMACEN."""
    _cambiar_estado(item, "anular_despacho", autor, despacho_id, comentario)
    recalcular_estado_del_pedido(item.pedido, autor, momento)


def pedir_reposicion(item: PedidoItem, observacion: str, autor, momento) -> PedidoItem:
    """HU06 CA3.1 y CA3.4: una sola reposición por línea observada."""
    if item.estado != PedidoItem.RECIBIDO_CON_OBSERVACION:
        raise TransicionNoPermitida(MENSAJE_SIN_OBSERVACION)
    if item.derivados.filter(tipo_origen="REPOSICION").exists():
        raise ValidacionNegocio(MENSAJE_YA_REPUESTO)
    nuevo = crear_reposicion(item, observacion, autor)
    recalcular_estado_del_pedido(item.pedido, autor, momento)
    return nuevo
