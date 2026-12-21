"""Datos de la conexión que quedan en la auditoría."""


def direccion_ip(request) -> str | None:
    """IP de quien hace la petición. Ejemplo: '190.12.34.56'.

    PENDIENTE: detrás del proxy del servidor (HT03) habrá que leer X-Forwarded-For,
    solo de proxies de confianza.
    """
    return request.META.get("REMOTE_ADDR")
