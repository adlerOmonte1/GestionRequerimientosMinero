"""Registrar el navegador que recibirá los avisos · HU08 · CU-08.1 · RF41."""

from apps.notificaciones.models import SuscripcionPush

from .validadores import validar_direccion_push

MAXIMO_DEL_AGENTE = 300


def guardar_suscripcion(suscripcion: dict, usuario, agente_usuario: str) -> SuscripcionPush:
    """HU08 CA1.4. `suscripcion`, como la da el navegador: {endpoint, keys: {p256dh, auth}}.

    Un navegador que ya estaba pasa a ser de quien inició sesión ahora y queda activo: así un
    teléfono compartido no recibe lo de otro.
    """
    endpoint = validar_direccion_push(suscripcion["endpoint"])
    guardada, _ = SuscripcionPush.objects.update_or_create(
        endpoint=endpoint,
        defaults={
            "usuario": usuario,
            "clave_p256dh": suscripcion["keys"]["p256dh"],
            "clave_auth": suscripcion["keys"]["auth"],
            "agente_usuario": agente_usuario[:MAXIMO_DEL_AGENTE] or None,
            "activo": True,
        },
    )
    return guardada
