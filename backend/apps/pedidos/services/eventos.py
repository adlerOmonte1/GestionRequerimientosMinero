"""Eventos de los pedidos y sus ítems · HU02 · HU08 · HU09 CU-09.1. Los usan `pedidos` y
`atencion`; los guarda la auditoría y avisa `notificaciones`, que no puede consultar los pedidos
(D08 §4.1): por eso cada evento lleva en `para_avisar` quién está implicado."""

from apps.pedidos.models import Pedido
from common.eventos import EventoDominio


def _hechos_para_avisar(pedido, autor, hechos: dict | None) -> dict:
    """HU08 CA1.1 y CA1.2. Lo común a todo aviso de un pedido, más lo propio del evento."""
    return {
        "pedido_id": pedido.pk,
        "urgente": pedido.tipo == Pedido.URGENTE,
        "solicitante_id": pedido.usuario_solicitante_id,
        "autor_nombre": autor.nombre_completo if autor else None,
        **(hechos or {}),
    }


def evento_de_pedido(
    nombre: str, accion: str, pedido, autor, *, hechos: dict | None = None, **detalle
) -> EventoDominio:
    """HU09 CA1.1. `detalle`: valores_anteriores, valores_nuevos y motivo."""
    return EventoDominio(
        nombre=nombre,
        accion=accion,
        entidad="pedido",
        entidad_id=pedido.pk,
        codigo_entidad=pedido.codigo,
        usuario_id=autor.pk,
        para_avisar=_hechos_para_avisar(pedido, autor, hechos),
        **detalle,
    )


def evento_de_item(
    nombre: str, accion: str, item, autor, *, hechos: dict | None = None, **detalle
) -> EventoDominio:
    """HU09 CA1.1. `autor` es None cuando lo hace el sistema (una tarea programada)."""
    return EventoDominio(
        nombre=nombre,
        accion=accion,
        entidad="pedido_item",
        entidad_id=item.pk,
        codigo_entidad=item.pedido.codigo,
        usuario_id=autor.pk if autor else None,
        para_avisar=_hechos_para_avisar(
            item.pedido, autor, {"item_nombre": item.descripcion, **(hechos or {})}
        ),
        **detalle,
    )


def listar_ids_de_responsables(item) -> list[int]:
    """HU04 CA2.1 · RF17. Quiénes tienen hoy a cargo el ítem (RF17): [4, 9]. Vacío si nadie."""
    vigentes = item.asignaciones.filter(fecha_retiro__isnull=True)
    return list(vigentes.values_list("usuario_asignado_id", flat=True))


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
