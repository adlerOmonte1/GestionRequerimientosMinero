"""Línea de tiempo de un pedido o de un ítem · HU09 · CU-09.2 · RF45.

Junta los cambios de estado del pedido, sus lecturas y los cambios de sus ítems, del más reciente
al más antiguo, como la W08. Los cambios de estado del pedido que ya se ven por sus ítems o por
la lectura no se repiten.
"""

from apps.pedidos.repositories import ItemRepositorio, PedidoRepositorio

ESTADOS_DEL_PEDIDO_QUE_SE_MUESTRAN = ("ENVIADO", "CERRADO", "ANULADO")


def _entrada(tipo: str, fecha_hora, usuario, **detalle) -> dict:
    entrada = {
        "tipo": tipo,
        "fecha_hora": fecha_hora,
        "usuario_nombre": usuario.nombre_completo if usuario else None,
        "estado": None,
        "evento": None,
        "comentario": None,
        "item_numero": None,
        "item_descripcion": None,
    }
    entrada.update(detalle)
    return entrada


def _numeros_de_los_items(pedido) -> dict[int, int]:
    """El «N.º» con que la pantalla muestra cada ítem: {id del ítem: 1, 2, …}."""
    return {item.pk: numero for numero, item in enumerate(pedido.items.all(), start=1)}


def _entrada_de_item(fila, numeros: dict[int, int]) -> dict:
    return _entrada(
        "ITEM",
        fila.fecha_hora,
        fila.usuario,
        estado=fila.estado_nuevo,
        evento=fila.evento,
        comentario=fila.comentario,
        item_numero=numeros.get(fila.pedido_item_id),
        item_descripcion=fila.pedido_item.descripcion,
    )


def _ordenar(entradas: list[dict]) -> list[dict]:
    return sorted(entradas, key=lambda entrada: entrada["fecha_hora"], reverse=True)


def linea_de_tiempo_del_pedido(pedido) -> list[dict]:
    """CU-09.2."""
    numeros = _numeros_de_los_items(pedido)
    entradas = []
    for fila in PedidoRepositorio.historial(pedido):
        if fila.estado_nuevo in ESTADOS_DEL_PEDIDO_QUE_SE_MUESTRAN:
            entradas.append(
                _entrada("PEDIDO", fila.fecha_hora, fila.usuario, estado=fila.estado_nuevo)
            )
    for lectura in pedido.lecturas.all():
        entradas.append(_entrada("LECTURA", lectura.fecha_hora, lectura.usuario))
    for fila in ItemRepositorio.historial_de_los_items(pedido):
        if fila.evento != "registrar":  # ya lo cuenta «Pedido enviado»
            entradas.append(_entrada_de_item(fila, numeros))
    return _ordenar(entradas)


def linea_de_tiempo_del_item(item) -> list[dict]:
    """CU-09.2 y CU-02.7 CA7.3."""
    numeros = _numeros_de_los_items(item.pedido)
    return _ordenar([_entrada_de_item(fila, numeros) for fila in ItemRepositorio.historial(item)])
