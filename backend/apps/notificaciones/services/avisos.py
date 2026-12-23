"""Guardar los avisos de cada evento · HU08 · CU-08.1 y CU-08.2 · SuscriptorNotificaciones del D08.

`apps.py` lo suscribe al publicador. La bandeja se guarda dentro de la transacción de la operación
(si se revierte, no queda el aviso) y el Web Push sale al confirmarla.
"""

from collections.abc import Callable

from django.db import transaction

from apps.notificaciones.models import Notificacion
from apps.notificaciones.repositories import DestinatarioRepositorio, NotificacionRepositorio
from common.eventos import EventoDominio

from .mensajes import Aviso, armar_aviso
from .push import enviar_avisos

# Cada aviso apunta a un registro y abre su pantalla (CA1.5). El evento trae uno de los tres.
SECCION_POR_REFERENCIA = {
    "pedido_id": "pedidos",
    "despacho_id": "despachos",
    "orden_mantenimiento_id": "mantenimiento",
}


def _referencia_del_aviso(hechos: dict) -> str:
    """{'orden_mantenimiento_id': 4, …} → 'orden_mantenimiento_id'."""
    for campo in SECCION_POR_REFERENCIA:
        if campo in hechos:
            return campo
    raise ValueError("Un evento que avisa debe decir de qué registro se trata.")


def _resolver_destinatarios(aviso: Aviso, autor_id: int | None) -> list[int]:
    """CA1.2 y CA1.3: los implicados, activos, sin quien hizo la acción."""
    if aviso.destinatarios_ids is None:
        candidatos = DestinatarioRepositorio.ids_de_la_sede(aviso.sede)
    else:
        candidatos = DestinatarioRepositorio.ids_activos(aviso.destinatarios_ids)
    return [usuario_id for usuario_id in candidatos if usuario_id != autor_id]


def _ya_se_alerto(aviso: Aviso, pedido_id: int) -> bool:
    """CU-08.3 CA3.5."""
    if aviso.tipo != Notificacion.ALERTA_PLAZO:
        return False
    return NotificacionRepositorio.existe_alerta(pedido_id, aviso.titulo)


def crear_avisos(evento: EventoDominio, *, enviar: Callable = enviar_avisos) -> None:
    """HU08 CA1.1 a CA1.5 y CA3.5: una fila en la bandeja por cada destinatario."""
    aviso = armar_aviso(evento)
    if aviso is None:
        return
    referencia = _referencia_del_aviso(evento.para_avisar)
    registro_id = evento.para_avisar[referencia]
    if _ya_se_alerto(aviso, registro_id):
        return

    ids = []
    for usuario_id in _resolver_destinatarios(aviso, evento.usuario_id):
        notificacion = Notificacion.objects.create(
            usuario_destino_id=usuario_id,
            tipo=aviso.tipo,
            titulo=aviso.titulo,
            mensaje=aviso.mensaje,
            enlace=f"/{SECCION_POR_REFERENCIA[referencia]}/{evento.codigo_entidad}",  # CA1.5
            **{referencia: registro_id},
        )
        ids.append(notificacion.pk)
    if ids:
        transaction.on_commit(lambda: enviar(ids), robust=True)
