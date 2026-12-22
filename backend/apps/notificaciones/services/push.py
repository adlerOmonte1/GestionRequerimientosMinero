"""Enviar los avisos por Web Push · HU08 · CU-08.1 · RF41 · CanalWebPush del D08.

Se envía después de confirmar la operación (D06 §12.1). Un fallo del servicio push nunca la
revierte: el aviso ya está en la bandeja y `reintentar_push` lo vuelve a intentar.
"""

import json
import logging
from collections.abc import Callable
from datetime import timedelta

from django.conf import settings
from pywebpush import WebPushException, webpush

from apps.notificaciones.models import Notificacion, SuscripcionPush
from apps.notificaciones.repositories import NotificacionRepositorio, SuscripcionRepositorio
from common.reloj import Reloj, reloj_del_sistema

SEGUNDOS_DE_ESPERA = 3  # la respuesta al usuario no puede quedar colgada del servicio push
SEGUNDOS_QUE_EL_SERVICIO_GUARDA_EL_AVISO = 24 * 60 * 60  # teléfono apagado o sin señal
MAXIMO_DE_INTENTOS = 4  # el primero y tres reintentos (D06 §12.1)
# Lo recién creado lo está enviando la propia operación: el cron no lo toca todavía.
ESPERA_ANTES_DE_REINTENTAR = timedelta(minutes=1)
RESPUESTAS_DE_SUSCRIPCION_CADUCADA = (404, 410)

registro = logging.getLogger(__name__)


class SuscripcionCaducadaError(Exception):
    """El navegador ya no existe para el servicio push."""


def escribir_contenido(notificacion: Notificacion) -> str:
    """HU08 CA1.5. El formato que entiende el service worker de Angular: muestra el aviso y, al
    tocarlo, abre el registro."""
    al_tocar = {"operation": "navigateLastFocusedOrOpen", "url": notificacion.enlace}
    return json.dumps(
        {
            "notification": {
                "title": notificacion.titulo,
                "body": notificacion.mensaje,
                "icon": "assets/icons/icon-192x192.png",
                "data": {"onActionClick": {"default": al_tocar}},
            }
        }
    )


def entregar_por_web_push(suscripcion: SuscripcionPush, contenido: str) -> None:
    """HU08 CA1.1 · D06 §12.1: 404 y 410 significan que el navegador ya no existe."""
    try:
        webpush(
            subscription_info={
                "endpoint": suscripcion.endpoint,
                "keys": {"p256dh": suscripcion.clave_p256dh, "auth": suscripcion.clave_auth},
            },
            data=contenido,
            vapid_private_key=settings.VAPID_PRIVATE_KEY,
            vapid_claims={"sub": settings.VAPID_SUBJECT},  # nuevo cada vez: webpush lo completa
            timeout=SEGUNDOS_DE_ESPERA,
            ttl=SEGUNDOS_QUE_EL_SERVICIO_GUARDA_EL_AVISO,
        )
    except WebPushException as error:
        respuesta = error.response
        if respuesta is not None and respuesta.status_code in RESPUESTAS_DE_SUSCRIPCION_CADUCADA:
            raise SuscripcionCaducadaError from error
        raise


Entrega = Callable[[SuscripcionPush, str], None]


def _entregar_a_cada_navegador(
    notificacion: Notificacion, suscripciones: list, entregar: Entrega, momento
) -> tuple[int, int]:
    """Devuelve (entregadas, fallidas). La caducada se desactiva y no cuenta en ninguna."""
    contenido = escribir_contenido(notificacion)
    entregadas = 0
    fallidas = 0
    for suscripcion in suscripciones:
        try:
            entregar(suscripcion, contenido)
        except SuscripcionCaducadaError:
            suscripcion.activo = False
            suscripcion.save(update_fields=["activo"])
        except Exception:  # cualquier otra falla queda para reintentar (D06 §12.1)
            registro.warning("No se pudo enviar el aviso %s", notificacion.pk, exc_info=True)
            fallidas += 1
        else:
            suscripcion.fecha_ultimo_envio = momento
            suscripcion.save(update_fields=["fecha_ultimo_envio"])
            entregadas += 1
    return entregadas, fallidas


def _enviar_aviso(notificacion: Notificacion, entregar: Entrega, momento) -> None:
    usuario_id = notificacion.usuario_destino_id
    suscripciones = list(SuscripcionRepositorio.activas_del_usuario(usuario_id))
    entregadas, fallidas = _entregar_a_cada_navegador(
        notificacion, suscripciones, entregar, momento
    )
    if entregadas:
        notificacion.intentos += 1
        notificacion.estado_envio = Notificacion.ENVIADA
        notificacion.fecha_envio = momento
    elif fallidas:
        notificacion.intentos += 1
        if notificacion.intentos >= MAXIMO_DE_INTENTOS:
            notificacion.estado_envio = Notificacion.FALLIDA
    else:  # no tiene navegadores, o todos caducaron (CA2.4: le queda la bandeja)
        notificacion.estado_envio = Notificacion.SIN_SUSCRIPCION
    notificacion.save(update_fields=["intentos", "estado_envio", "fecha_envio"])


def enviar_avisos(
    ids: list[int],
    *,
    entregar: Entrega = entregar_por_web_push,
    reloj: Reloj = reloj_del_sistema,
) -> None:
    """HU08 CA1.1: se llama al confirmar la operación."""
    for notificacion in NotificacionRepositorio.con_ids(ids):
        _enviar_aviso(notificacion, entregar, reloj.ahora())


def reintentar_envios(
    *,
    entregar: Entrega = entregar_por_web_push,
    reloj: Reloj = reloj_del_sistema,
) -> int:
    """HU08 CA1.1 · `reintentar_push`, cada 5 minutos. Devuelve cuántos avisos volvió a intentar."""
    limite = reloj.ahora() - ESPERA_ANTES_DE_REINTENTAR
    pendientes = list(NotificacionRepositorio.con_envio_pendiente_antes_de(limite))
    for notificacion in pendientes:
        _enviar_aviso(notificacion, entregar, reloj.ahora())
    return len(pendientes)
