"""Eventos de los pedidos y sus ítems · HU02 · HU09 CU-09.1. Los usan `pedidos` y `atencion`; los
guarda la auditoría y, desde el módulo 6, avisan."""

from common.eventos import EventoDominio


def evento_de_pedido(nombre: str, accion: str, pedido, autor, **detalle) -> EventoDominio:
    """HU09 CA1.1. `detalle`: valores_anteriores, valores_nuevos y motivo."""
    return EventoDominio(
        nombre=nombre,
        accion=accion,
        entidad="pedido",
        entidad_id=pedido.pk,
        codigo_entidad=pedido.codigo,
        usuario_id=autor.pk,
        **detalle,
    )


def evento_de_item(nombre: str, accion: str, item, autor, **detalle) -> EventoDominio:
    """HU09 CA1.1. `autor` es None cuando lo hace el sistema (una tarea programada)."""
    return EventoDominio(
        nombre=nombre,
        accion=accion,
        entidad="pedido_item",
        entidad_id=item.pk,
        codigo_entidad=item.pedido.codigo,
        usuario_id=autor.pk if autor else None,
        **detalle,
    )


def valores_del_item(item) -> dict:
    """HU09 CA4.2. Lo que la auditoría guarda de un ítem: {'descripcion': 'Teflón', 'cantidad':
    '4.000', …}.
    """
    return {
        "nombre": item.descripcion,
        "cantidad": str(item.cantidad),
        "unidad": item.unidad_medida.nombre,
        "finalidad_uso": item.finalidad_uso,
        "marca_preferida": item.marca_preferida,
        "medida_especificacion": item.medida_especificacion,
        "equipo_destino": item.equipo_destino,
        "reemplaza_malogrado": item.reemplaza_malogrado,
        "perecible": item.perecible,
        "observacion": item.observacion,
    }
