"""Eventos de mantenimiento · HU07 · HU08 · HU09. Los guarda la auditoría y avisa
`notificaciones`, que no puede consultar las órdenes (D08 §4.1): por eso cada evento lleva en
`para_avisar` a quién le toca."""

from apps.mantenimiento.repositories import OrdenRepositorio
from common.eventos import EventoDominio


def evento_de_orden(
    nombre: str, accion: str, orden, autor, *, hechos: dict | None = None, **detalle
) -> EventoDominio:
    """HU09 CA1.1. `detalle`: valores_anteriores, valores_nuevos y motivo."""
    para_avisar = {
        "orden_mantenimiento_id": orden.pk,
        "equipo_nombre": orden.equipo.nombre_visible,
        "autor_nombre": autor.nombre_completo,
        "implicados_ids": OrdenRepositorio.ids_de_implicados(orden),
        **(hechos or {}),
    }
    return EventoDominio(
        nombre=nombre,
        accion=accion,
        entidad="orden_mantenimiento",
        entidad_id=orden.pk,
        codigo_entidad=orden.codigo,
        usuario_id=autor.pk,
        para_avisar=para_avisar,
        **detalle,
    )
