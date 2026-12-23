"""Eventos de los despachos · HU05, HU06 · HU09 CU-09.1. Los guarda la auditoría y avisa
`notificaciones`, que no puede consultar los despachos (D08 §4.1): por eso cada evento lleva en
`para_avisar` a qué sede le toca enterarse."""

from common.eventos import EventoDominio

SEDE_CONTRARIA = {"UNIDAD_MINERA": "OFICINA", "OFICINA": "UNIDAD_MINERA"}


def evento_de_despacho(
    nombre: str, accion: str, despacho, autor, *, hechos: dict | None = None, **detalle
) -> EventoDominio:
    """HU09 CA1.1. `detalle`: valores_anteriores, valores_nuevos, motivo y se_audita."""
    return EventoDominio(
        nombre=nombre,
        accion=accion,
        entidad="despacho",
        entidad_id=despacho.pk,
        codigo_entidad=despacho.codigo,
        usuario_id=autor.pk,
        para_avisar={
            "despacho_id": despacho.pk,
            "sede_que_recibe": despacho.sede_que_recibe,
            "sede_que_envia": SEDE_CONTRARIA[despacho.sede_que_recibe],
            "placa": despacho.vehiculo.placa,
            "autor_nombre": autor.nombre_completo,
            **(hechos or {}),
        },
        **detalle,
    )


def evento_de_reposicion(nuevo, original, observacion: str, autor) -> EventoDominio:
    """HU06 CA3.1: queda auditada la línea nueva y la oficina se entera."""
    return EventoDominio(
        nombre="ReposicionSolicitada",
        accion="CREAR",
        entidad="pedido_item",
        entidad_id=nuevo.pk,
        codigo_entidad=original.pedido.codigo,
        usuario_id=autor.pk,
        valores_nuevos={
            "nombre": nuevo.descripcion,
            "cantidad": str(nuevo.cantidad),
            "observacion": observacion,
        },
        para_avisar={
            "pedido_id": original.pedido_id,
            "item_nombre": nuevo.descripcion,
            "observacion": observacion,
            "autor_nombre": autor.nombre_completo,
        },
    )
