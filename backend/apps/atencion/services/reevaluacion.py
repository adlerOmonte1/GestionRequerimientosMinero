"""Volver un ítem a pendiente · HU04 · CU-04.1 (revertir), CU-04.5 (reevaluar) y CU-04.6
(reactivar) · RN08, RN10, RN25.

Secuencia: docs/modulos/M03-atencion-oficina/diagramas/secuencia/CU-04.5-* y CU-04.6-*
"""

from django.db import transaction
from django.utils import timezone

from apps.atencion.repositories import ItemsAtendidosRepositorio
from apps.pedidos.models import PedidoItem
from apps.pedidos.services.eventos import evento_de_item
from common.eventos import Accion, PublicadorEventos, publicador_global
from common.reloj import Reloj, reloj_del_sistema

from .cambios import aplicar_transicion, bloquear_item, guardar_item, limpiar_datos_de_la_decision
from .responsables import retirar_responsables
from .validadores import exigir_texto

MENSAJE_SIN_COMENTARIO_DE_REVERSION = "Escriba por qué revierte la decisión."
MENSAJE_SIN_COMENTARIO_DE_REEVALUACION = "Escriba por qué se vuelve a evaluar."


def _volver_a_registrado(
    item, evento: str, comentario: str, autor, momento, publicador, nombre_del_evento: str
) -> PedidoItem:
    """Lo decidido sale del ítem y queda en la línea de tiempo y en la auditoría."""
    estado_anterior = item.estado
    motivo_anterior = item.motivo_no_envio.nombre if item.motivo_no_envio else None
    aplicar_transicion(item, evento, autor, comentario)
    limpiar_datos_de_la_decision(item)
    retirar_responsables(item, autor, momento)
    guardar_item(item, autor, momento)
    publicador.publicar(
        evento_de_item(
            nombre_del_evento,
            Accion.CAMBIAR_ESTADO,
            item,
            autor,
            motivo=comentario,
            valores_anteriores={"estado": estado_anterior, "motivo_no_envio": motivo_anterior},
            valores_nuevos={"nombre": item.descripcion, "estado": item.estado},
        )
    )
    return item


def revertir_decision(
    item: PedidoItem,
    comentario: str,
    autor,
    *,
    version: int,
    publicador: PublicadorEventos = publicador_global,
    reloj: Reloj = reloj_del_sistema,
) -> PedidoItem:
    """CU-04.1 CA1.7 y CU-04.6 CA6.4: desde POR_COMPRAR, EN_ALMACEN o POSTERGADO (RN25)."""
    comentario = exigir_texto(comentario, MENSAJE_SIN_COMENTARIO_DE_REVERSION, "comentario")
    with transaction.atomic():
        item = bloquear_item(item, version)
        return _volver_a_registrado(
            item, "revertir", comentario, autor, reloj.ahora(), publicador, "DecisionRevertida"
        )


def reevaluar_no_enviado(
    item: PedidoItem,
    comentario: str,
    autor,
    *,
    version: int,
    publicador: PublicadorEventos = publicador_global,
    reloj: Reloj = reloj_del_sistema,
) -> PedidoItem:
    """CU-04.5 CA5.3 a CA5.5. Si el pedido estaba CERRADO, el recálculo lo reabre (RN08)."""
    comentario = exigir_texto(comentario, MENSAJE_SIN_COMENTARIO_DE_REEVALUACION, "comentario")
    with transaction.atomic():
        item = bloquear_item(item, version)
        return _volver_a_registrado(
            item, "reevaluar", comentario, autor, reloj.ahora(), publicador, "ItemReevaluado"
        )


def reactivar_postergados(
    *, publicador: PublicadorEventos = publicador_global, reloj: Reloj = reloj_del_sistema
) -> int:
    """CU-04.6 CA6.3: lo corre cron cada día. Conserva el motivo y la fecha prevista para que la
    bandeja los muestre como «Postergados cuya fecha llegó». Devuelve cuántos reactivó."""
    momento = reloj.ahora()
    reactivados = 0
    for vencido in ItemsAtendidosRepositorio.postergados_hasta(timezone.localdate(momento)):
        with transaction.atomic():
            item = bloquear_item(vencido, vencido.version)
            item.descripcion_reemplazo = None  # no existe en REGISTRADO (ck_pedido_item_05)
            aplicar_transicion(item, "llegar_fecha", None)
            guardar_item(item, None, momento)
            publicador.publicar(
                evento_de_item(
                    "ItemReactivado",
                    Accion.CAMBIAR_ESTADO,
                    item,
                    None,
                    valores_anteriores={"estado": PedidoItem.POSTERGADO},
                    valores_nuevos={"nombre": item.descripcion, "estado": item.estado},
                )
            )
        reactivados += 1
    return reactivados
