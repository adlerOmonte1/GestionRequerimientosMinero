"""La bandeja de cada persona · HU08 · CU-08.2 · RF42.

Marcar como leído es un dato personal de la bandeja, no un cambio del negocio: no publica evento.
"""

from apps.notificaciones.models import Notificacion
from apps.notificaciones.repositories import NotificacionRepositorio
from common.reloj import Reloj, reloj_del_sistema


def marcar_leida(notificacion: Notificacion, *, reloj: Reloj = reloj_del_sistema) -> Notificacion:
    """HU08 CA2.2. Si ya estaba leída, conserva la primera fecha."""
    if notificacion.fecha_lectura is None:
        notificacion.fecha_lectura = reloj.ahora()
        notificacion.save(update_fields=["fecha_lectura"])
    return notificacion


def marcar_todas_como_leidas(usuario, *, reloj: Reloj = reloj_del_sistema) -> int:
    """HU08 CA2.3. Devuelve cuántas marcó."""
    pendientes = NotificacionRepositorio.no_leidas_del_usuario(usuario.pk)
    return pendientes.update(fecha_lectura=reloj.ahora())
