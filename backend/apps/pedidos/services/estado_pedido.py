"""Estado calculado del pedido · HU02 · CU-02.8 · D03 §8.3, RN02: sale de sus ítems, sus lecturas y
sus recepciones; nadie lo elige."""

from apps.pedidos.repositories import PedidoRepositorio

from .historial import registrar_cambio_de_pedido

ESTADOS_QUE_CIERRAN = {"RECIBIDO", "RECIBIDO_CON_OBSERVACION", "NO_ENVIADO"}


def calcular_estado_del_pedido(
    *, anulado: bool, estados_de_items: list[str], hay_recepciones: bool, leido: bool
) -> str:
    """HU02 CA8.2 y RN02. El primer estado cuya condición se cumple, en el orden del D03 §8.3.

    Ejemplo: ítems DESPACHADO y EN_ALMACEN, sin recepciones → 'DESPACHO_PARCIAL'.
    """
    vigentes = [estado for estado in estados_de_items if estado != "ANULADO"]
    sin_estado_final = [estado for estado in vigentes if estado not in ESTADOS_QUE_CIERRAN]

    if anulado or (estados_de_items and not vigentes):
        return "ANULADO"
    if vigentes and not sin_estado_final:
        return "CERRADO"
    if hay_recepciones:
        return "RECIBIDO_CON_PENDIENTES"
    if "DESPACHADO" in vigentes:
        return _estado_con_algo_despachado(sin_estado_final)
    if any(estado != "REGISTRADO" for estado in vigentes):
        return "EN_ATENCION"
    if leido:
        return "LEIDO"
    return "ENVIADO"


def _estado_con_algo_despachado(sin_estado_final: list[str]) -> str:
    if all(estado == "DESPACHADO" for estado in sin_estado_final):
        return "DESPACHADO"
    return "DESPACHO_PARCIAL"


def recalcular_estado_del_pedido(pedido, autor, momento) -> None:
    """Guarda el estado nuevo y su historial, si cambió. Se llama dentro de la transacción de
    cada cambio de ítem o de lectura (CU-04.8 CA8.2)."""
    estado_anterior = pedido.estado
    pedido.estado = calcular_estado_del_pedido(
        anulado=pedido.fecha_anulacion is not None,
        estados_de_items=PedidoRepositorio.estados_de_los_items(pedido),
        hay_recepciones=PedidoRepositorio.tiene_recepciones(pedido),
        leido=PedidoRepositorio.fue_leido(pedido),
    )
    if pedido.estado == estado_anterior:
        return
    pedido.fecha_cierre = momento if pedido.estado == "CERRADO" else None
    pedido.save(update_fields=["estado", "fecha_cierre"])
    registrar_cambio_de_pedido(pedido, estado_anterior, autor)
